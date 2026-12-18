"""SHIELD-R2 CutCert-Plexus and SHIELD-R7 Network-Cert contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.version import BAR_INCREMENT


class NetworkEvidenceSource(str, Enum):
    PHYSICAL_INTERACTION = "PHYSICAL_INTERACTION"
    FUNCTIONAL_ASSOCIATION = "FUNCTIONAL_ASSOCIATION"
    COEXPRESSION = "COEXPRESSION"
    REGULATORY_RELATIONSHIP = "REGULATORY_RELATIONSHIP"
    CURATED_PATHWAY = "CURATED_PATHWAY"
    PREDICTED_RELATIONSHIP = "PREDICTED_RELATIONSHIP"
    COMPOSITE_NETWORK = "COMPOSITE_NETWORK"


class RankingNestingStatus(str, Enum):
    FROZEN_RANKING_NESTED = "FROZEN_RANKING_NESTED"
    ADAPTIVE_RANKING = "ADAPTIVE_RANKING"
    SCHEDULE_DEPENDENT = "SCHEDULE_DEPENDENT"
    TIE_SENSITIVE = "TIE_SENSITIVE"
    RANKING_UNSTABLE = "RANKING_UNSTABLE"
    NESTING_NOT_ESTABLISHED = "NESTING_NOT_ESTABLISHED"


class GeneAttributionStatus(str, Enum):
    MODULE_ASSOCIATION_SUPPORTED = "MODULE_ASSOCIATION_SUPPORTED"
    NETWORK_CONNECTOR = "NETWORK_CONNECTOR"
    NETWORK_PRIORITIZED = "NETWORK_PRIORITIZED"
    GENE_ASSOCIATION_AVAILABLE = "GENE_ASSOCIATION_AVAILABLE"
    GENE_ASSOCIATION_UNAVAILABLE = "GENE_ASSOCIATION_UNAVAILABLE"
    GENE_ATTRIBUTION_AMBIGUOUS = "GENE_ATTRIBUTION_AMBIGUOUS"
    GENE_EFFECTOR_NOT_IDENTIFIED = "GENE_EFFECTOR_NOT_IDENTIFIED"


@dataclass(frozen=True, slots=True)
class NetworkDefinition:
    network_id: str
    source: str
    source_version: str
    edge_semantics: NetworkEvidenceSource
    directed: bool = False
    weighted: bool = True
    signed: bool = False
    node_count: int = 0
    measured_node_coverage: float = 1.0
    content_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "network_id": self.network_id,
            "source": self.source,
            "source_version": self.source_version,
            "edge_semantics": self.edge_semantics.value,
            "directed": self.directed,
            "weighted": self.weighted,
            "signed": self.signed,
            "node_count": self.node_count,
            "measured_node_coverage": self.measured_node_coverage,
            "content_digest": self.content_digest,
        }


@dataclass(frozen=True, slots=True)
class NetworkBoundaryAssessment:
    module_id: str
    network_id: str
    node_count: int
    internal_edge_weight: float
    boundary_edge_weight: float
    module_volume: float
    boundary_fraction: Lifted[float]
    disconnected_components: int
    missing_network_coverage: int = 0
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/NetworkBoundaryAssessmentV1",
            "module_id": self.module_id,
            "network_id": self.network_id,
            "node_count": self.node_count,
            "internal_edge_weight": self.internal_edge_weight,
            "boundary_edge_weight": self.boundary_edge_weight,
            "module_volume": self.module_volume,
            "boundary_fraction": self.boundary_fraction.to_dict(),
            "disconnected_components": self.disconnected_components,
            "missing_network_coverage": self.missing_network_coverage,
            "bar_increment": self.bar_increment,
        }


def compute_boundary_assessment(
    *,
    module_id: str,
    network_id: str,
    module_nodes: Sequence[str],
    edges: Sequence[tuple[str, str, float]],
    network_node_universe: frozenset[str] | None = None,
) -> NetworkBoundaryAssessment:
    """Compute W_in, W_out, vol(S)=2*W_in+W_out, boundary fraction B(S)=W_out/vol(S), and components."""
    mod_set = set(module_nodes)
    w_in = 0.0
    w_out = 0.0
    adj: dict[str, set[str]] = {u: set() for u in mod_set}
    for u, v, w in edges:
        if w < 0:
            raise ValueError("Undirected nonnegative boundary assessment does not accept negative edge weights.")
        in_u = u in mod_set
        in_v = v in mod_set
        if in_u and in_v and u != v:
            w_in += float(w)
            adj[u].add(v)
            adj[v].add(u)
        elif in_u != in_v:
            w_out += float(w)

    vol = 2.0 * w_in + w_out
    if vol <= 0.0:
        b_frac = Lifted.missing(
            MissingReason.INSUFFICIENT_INFORMATION,
            source_engine="enter-magma",
            operation_id="cutcert_plexus.boundary_fraction",
            detail="Module volume is zero; boundary fraction B(S) is undefined.",
        )
    else:
        b_frac = Lifted.observed(w_out / vol)

    # Count connected components inside module
    visited: set[str] = set()
    comps = 0
    for node in sorted(mod_set):
        if node in visited:
            continue
        comps += 1
        stack = [node]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            stack.extend(adj[cur] - visited)

    missing_cov = 0
    if network_node_universe is not None:
        missing_cov = len(mod_set - set(network_node_universe))

    return NetworkBoundaryAssessment(
        module_id=module_id,
        network_id=network_id,
        node_count=len(mod_set),
        internal_edge_weight=w_in,
        boundary_edge_weight=w_out,
        module_volume=vol,
        boundary_fraction=b_frac,
        disconnected_components=comps,
        missing_network_coverage=missing_cov,
    )


def assess_nested_selection(
    rankings_by_step: Sequence[Sequence[str]],
    *,
    is_frozen_ranking: bool = False,
    has_ties: bool = False,
) -> dict[str, Any]:
    """Verify whether top-k sets S_1 <= S_2 <= ... are nested vs schedule-dependent (SHIELD-INV-021)."""
    if not rankings_by_step:
        return {"nested": False, "status": RankingNestingStatus.NESTING_NOT_ESTABLISHED.value, "reversals": 0}
    if has_ties:
        return {"nested": False, "status": RankingNestingStatus.TIE_SENSITIVE.value, "reversals": 0}
    if is_frozen_ranking:
        base = list(rankings_by_step[0])
        nested = all(list(seq) == base[: len(seq)] for seq in rankings_by_step)
        return {
            "nested": nested,
            "status": RankingNestingStatus.FROZEN_RANKING_NESTED.value if nested else RankingNestingStatus.RANKING_UNSTABLE.value,
            "reversals": 0 if nested else 1,
        }

    # Adaptive: check whether relative order of surviving items changed between steps
    reversals = 0
    prev = list(rankings_by_step[0])
    for cur in rankings_by_step[1:]:
        cur_list = list(cur)
        common_prev = [x for x in prev if x in cur_list]
        common_cur = [x for x in cur_list if x in prev]
        if common_prev != common_cur:
            reversals += 1
        prev = cur_list
    status = RankingNestingStatus.ADAPTIVE_RANKING if reversals == 0 else RankingNestingStatus.SCHEDULE_DEPENDENT
    return {"nested": reversals == 0, "status": status.value, "reversals": reversals}


def classify_module_gene_evidence(
    *,
    gene_id: str,
    in_enriched_module: bool,
    is_network_hub: bool,
    individual_gene_p: float | None,
) -> dict[str, Any]:
    """Enforce root-vs-path separation: a hub without individual gene evidence is NETWORK_CONNECTOR, never promoted."""
    if individual_gene_p is None:
        status = GeneAttributionStatus.NETWORK_CONNECTOR if is_network_hub else GeneAttributionStatus.GENE_ASSOCIATION_UNAVAILABLE
        return {
            "gene_id": gene_id,
            "status": status.value,
            "module_association_supported": in_enriched_module,
            "individual_gene_promoted": False,
            "causal_effector_identified": False,
            "bar_increment": BAR_INCREMENT,
        }
    return {
        "gene_id": gene_id,
        "status": GeneAttributionStatus.GENE_ASSOCIATION_AVAILABLE.value,
        "individual_gene_p": float(individual_gene_p),
        "module_association_supported": in_enriched_module,
        "individual_gene_promoted": False,  # Requires independent confirmation, never automatic from module
        "causal_effector_identified": False,
        "bar_increment": BAR_INCREMENT,
    }
