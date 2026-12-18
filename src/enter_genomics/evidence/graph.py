"""Integrated scientific evidence dependency graph (EG-020 / DISC-R6 / ENTER-DEPEND / EG-902 / EG-909 / EG-910).

Permanent replication invariants:
- N_analysis_methods != N_independent_datasets
- Distinct files != independent cohorts
- Missing overlap edges represent ``UNKNOWN_DEPENDENCE``, never ``VERIFIED_INDEPENDENT``
  unless an explicit independence witness edge is recorded.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from enter_genomics.algorithms.consensus_and_capacity import certified_independence_capacity


class DependenceStatus(str, Enum):
    VERIFIED_INDEPENDENT = "VERIFIED_INDEPENDENT"
    KNOWN_OVERLAP = "KNOWN_OVERLAP"
    PARTIAL_OVERLAP = "PARTIAL_OVERLAP"
    SHARED_REFERENCE = "SHARED_REFERENCE"
    SHARED_ESTIMATION_ERROR = "SHARED_ESTIMATION_ERROR"
    SELECTION_DEPENDENT = "SELECTION_DEPENDENT"
    UNKNOWN_DEPENDENCE = "UNKNOWN_DEPENDENCE"


class EvidenceNodeType(str, Enum):
    DATASET = "DATASET"
    COHORT = "COHORT"
    POPULATION = "POPULATION"
    PHENOTYPE = "PHENOTYPE"
    VARIANT = "VARIANT"
    VARIANT_UNIVERSE = "VARIANT_UNIVERSE"
    LD_REFERENCE = "LD_REFERENCE"
    GENE = "GENE"
    TRANSCRIPT = "TRANSCRIPT"
    MOLECULAR_TRAIT = "MOLECULAR_TRAIT"
    BIOLOGICAL_MEASUREMENT = "BIOLOGICAL_MEASUREMENT"
    METHOD = "METHOD"
    ESTIMAND = "ESTIMAND"
    HYPOTHESIS = "HYPOTHESIS"
    RESULT = "RESULT"
    DIAGNOSTIC = "DIAGNOSTIC"
    EXECUTION_WITNESS = "EXECUTION_WITNESS"
    VALIDATION_ARTIFACT = "VALIDATION_ARTIFACT"
    CLAIM = "CLAIM"
    SCIENTIFIC_OBLIGATION = "SCIENTIFIC_OBLIGATION"


class EvidenceEdgeType(str, Enum):
    DERIVED_FROM = "DERIVED_FROM"
    READS = "READS"
    USES_REFERENCE = "USES_REFERENCE"
    SHARES_PARTICIPANTS = "SHARES_PARTICIPANTS"
    PARTIAL_OVERLAP = "PARTIAL_OVERLAP"
    USES_SAME_VARIANTS = "USES_SAME_VARIANTS"
    SHARES_ESTIMATION_ERROR = "SHARES_ESTIMATION_ERROR"
    SELECTED_USING = "SELECTED_USING"
    VERIFIED_INDEPENDENT = "VERIFIED_INDEPENDENT"
    MEASURES = "MEASURES"
    PREDICTS = "PREDICTS"
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    CONDITIONED_ON = "CONDITIONED_ON"
    VALIDATED_BY = "VALIDATED_BY"
    REQUIRES_ASSUMPTION = "REQUIRES_ASSUMPTION"
    BLOCKED_BY = "BLOCKED_BY"
    SUPERSEDES = "SUPERSEDES"


@dataclass(frozen=True)
class EvidenceNode:
    node_id: str
    node_type: EvidenceNodeType
    label: str
    content_digest: str | None = None
    metadata: tuple[tuple[str, Any], ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "label": self.label,
            "content_digest": self.content_digest,
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True)
class EvidenceEdge:
    source_id: str
    target_id: str
    edge_type: EvidenceEdgeType
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "detail": self.detail,
        }


@dataclass
class EvidenceGraph:
    nodes: dict[str, EvidenceNode] = field(default_factory=dict)
    edges: list[EvidenceEdge] = field(default_factory=list)

    def add_node(
        self,
        node_id: str,
        node_type: EvidenceNodeType,
        label: str,
        *,
        content_digest: str | None = None,
        metadata: dict[str, Any] | None = None,
        allow_overwrite: bool = True,
    ) -> EvidenceNode:
        """Add an evidence node; set allow_overwrite=False to enforce EG-909 duplicate-ID rejection."""
        if not allow_overwrite and node_id in self.nodes:
            raise ValueError(f"Duplicate scientific node identifier rejected (EG-909): {node_id!r}")
        node = EvidenceNode(
            node_id=node_id,
            node_type=node_type,
            label=label,
            content_digest=content_digest,
            metadata=tuple(sorted((metadata or {}).items())),
        )
        self.nodes[node_id] = node
        return node

    def add_edge(self, source_id: str, target_id: str, edge_type: EvidenceEdgeType, detail: str = "") -> EvidenceEdge:
        edge = EvidenceEdge(source_id=source_id, target_id=target_id, edge_type=edge_type, detail=detail)
        self.edges.append(edge)
        return edge

    def verify_referential_integrity(self) -> dict[str, Any]:
        """EG-910: Verify all edges reference existing nodes and flag contradictory independence declarations."""
        missing_endpoints: list[dict[str, str]] = []
        for e in self.edges:
            if e.source_id not in self.nodes or e.target_id not in self.nodes:
                missing_endpoints.append({
                    "source_id": e.source_id,
                    "target_id": e.target_id,
                    "edge_type": e.edge_type.value,
                })

        contradictory_pairs: list[tuple[str, str]] = []
        pair_edge_map: dict[tuple[str, str], set[EvidenceEdgeType]] = {}
        for e in self.edges:
            key = (min(e.source_id, e.target_id), max(e.source_id, e.target_id))
            pair_edge_map.setdefault(key, set()).add(e.edge_type)
        for pair, etypes in pair_edge_map.items():
            if EvidenceEdgeType.VERIFIED_INDEPENDENT in etypes and (
                EvidenceEdgeType.SHARES_PARTICIPANTS in etypes or EvidenceEdgeType.PARTIAL_OVERLAP in etypes
            ):
                contradictory_pairs.append(pair)

        return {
            "ok": len(missing_endpoints) == 0 and len(contradictory_pairs) == 0,
            "missing_endpoints": missing_endpoints,
            "contradictory_independence_pairs": [list(p) for p in contradictory_pairs],
        }

    def pair_dependence_status(self, node_a: str, node_b: str) -> DependenceStatus:
        """Classify dependence between two dataset/evidence nodes.

        Absence of an overlap edge is ``UNKNOWN_DEPENDENCE``, never ``VERIFIED_INDEPENDENT``
        unless an explicit ``VERIFIED_INDEPENDENT`` witness edge exists (and no overlap edge exists).
        """
        if node_a == node_b:
            return DependenceStatus.KNOWN_OVERLAP
        na = self.nodes.get(node_a)
        nb = self.nodes.get(node_b)
        if na and nb and na.content_digest and nb.content_digest and na.content_digest == nb.content_digest:
            return DependenceStatus.KNOWN_OVERLAP

        pair_edges = [
            e.edge_type
            for e in self.edges
            if {e.source_id, e.target_id} == {node_a, node_b}
        ]
        if EvidenceEdgeType.SHARES_PARTICIPANTS in pair_edges:
            return DependenceStatus.KNOWN_OVERLAP
        if EvidenceEdgeType.PARTIAL_OVERLAP in pair_edges:
            return DependenceStatus.PARTIAL_OVERLAP
        if EvidenceEdgeType.SELECTED_USING in pair_edges:
            return DependenceStatus.SELECTION_DEPENDENT
        if EvidenceEdgeType.SHARES_ESTIMATION_ERROR in pair_edges:
            return DependenceStatus.SHARED_ESTIMATION_ERROR

        # Check shared LD / reference nodes
        refs_a = {e.target_id for e in self.edges if e.source_id == node_a and e.edge_type == EvidenceEdgeType.USES_REFERENCE}
        refs_b = {e.target_id for e in self.edges if e.source_id == node_b and e.edge_type == EvidenceEdgeType.USES_REFERENCE}
        if refs_a & refs_b:
            return DependenceStatus.SHARED_REFERENCE

        if EvidenceEdgeType.VERIFIED_INDEPENDENT in pair_edges:
            return DependenceStatus.VERIFIED_INDEPENDENT
        return DependenceStatus.UNKNOWN_DEPENDENCE

    def assess_dependence_matrix(self) -> list[dict[str, str]]:
        """Evaluate pairwise DependenceStatus across all DATASET nodes."""
        datasets = sorted(n.node_id for n in self.nodes.values() if n.node_type == EvidenceNodeType.DATASET)
        pairs: list[dict[str, str]] = []
        for i in range(len(datasets)):
            for j in range(i + 1, len(datasets)):
                st = self.pair_dependence_status(datasets[i], datasets[j])
                pairs.append({"node_a": datasets[i], "node_b": datasets[j], "status": st.value})
        return pairs

    def count_independent_primary_datasets(self) -> dict[str, Any]:
        """Separate dataset deduplication from positively verified independence (EG-902 / EG-ALG-10B)."""
        datasets = [n for n in self.nodes.values() if n.node_type == EvidenceNodeType.DATASET]
        parent = {d.node_id: d.node_id for d in datasets}

        def find(x: str) -> str:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: str, b: str) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        by_digest: dict[str, str] = {}
        distinct_verified_digests: set[str] = set()
        unhashed_nodes = 0
        for d in datasets:
            if d.content_digest:
                distinct_verified_digests.add(d.content_digest)
                if d.content_digest in by_digest:
                    union(by_digest[d.content_digest], d.node_id)
                else:
                    by_digest[d.content_digest] = d.node_id
            else:
                unhashed_nodes += 1

        for e in self.edges:
            if e.edge_type in {EvidenceEdgeType.SHARES_PARTICIPANTS, EvidenceEdgeType.PARTIAL_OVERLAP}:
                if e.source_id in parent and e.target_id in parent:
                    union(e.source_id, e.target_id)

        clusters: dict[str, list[str]] = {}
        for d in datasets:
            r = find(d.node_id)
            clusters.setdefault(r, []).append(d.node_id)

        dep_pairs = self.assess_dependence_matrix()
        status_counts: dict[str, int] = {}
        repcap_pairs: dict[tuple[str, str], str] = {}
        for p in dep_pairs:
            st = p["status"]
            status_counts[st] = status_counts.get(st, 0) + 1
            if st == DependenceStatus.VERIFIED_INDEPENDENT.value:
                repcap_pairs[(p["node_a"], p["node_b"])] = "VERIFIED_INDEPENDENT"
            elif st in {DependenceStatus.UNKNOWN_DEPENDENCE.value, DependenceStatus.SHARED_REFERENCE.value}:
                repcap_pairs[(p["node_a"], p["node_b"])] = "UNKNOWN"
            else:
                repcap_pairs[(p["node_a"], p["node_b"])] = "DEPENDENT"

        cap = certified_independence_capacity([d.node_id for d in datasets], repcap_pairs)
        verified_indep_pairs = status_counts.get(DependenceStatus.VERIFIED_INDEPENDENT.value, 0)
        # Positive witness required for verified replication (EG-902): clique size >= 2 in G_V
        verified_rep_count = cap["lower_bound"] if cap["lower_bound"] >= 2 else 0
        rep_status = "VERIFIED_WITHIN_SCOPE" if verified_rep_count >= 2 else "NOT_ESTABLISHED"

        integrity = self.verify_referential_integrity()
        distinct_content_count = len(distinct_verified_digests) + unhashed_nodes
        invariant_holds = bool(
            integrity["ok"]
            and verified_rep_count <= len(clusters)
            and cap["lower_bound"] <= cap["upper_bound"]
        )

        method_nodes = [n for n in self.nodes.values() if n.node_type == EvidenceNodeType.METHOD]
        return {
            "declared_dataset_count": len(datasets),
            "total_dataset_nodes": len(datasets),
            "distinct_content_count": distinct_content_count,
            "known_overlap_cluster_count": len(clusters),
            "independent_primary_datasets": len(clusters),  # Legacy field preserved for backward compatibility
            "verified_independent_pairs": verified_indep_pairs,
            "unknown_dependence_pairs": status_counts.get(DependenceStatus.UNKNOWN_DEPENDENCE.value, 0),
            "known_overlap_pairs": status_counts.get(DependenceStatus.KNOWN_OVERLAP.value, 0),
            "verified_replication_count": verified_rep_count,
            "replication_status": rep_status,
            "certified_capacity_lower": cap["lower_bound"],
            "certified_capacity_upper": cap["upper_bound"],
            "dependence_status_summary": status_counts,
            "total_analysis_methods": len(method_nodes),
            "clusters": list(clusters.values()),
            "referential_integrity_ok": integrity["ok"],
            "invariant_holds": invariant_holds,
        }

    def count_independent_donors(self) -> int:
        """EG-MT-021: Duplicated donor libraries do not increment independent donor count."""
        donors: set[str] = set()
        for n in self.nodes.values():
            if n.node_type == EvidenceNodeType.BIOLOGICAL_MEASUREMENT:
                meta = dict(n.metadata)
                donor_id = meta.get("donor_id")
                if donor_id:
                    donors.add(str(donor_id))
        return len(donors)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [n.to_dict() for n in self.nodes.values()],
            "edges": [e.to_dict() for e in self.edges],
            "dependence_pairs": self.assess_dependence_matrix(),
            "independence_summary": self.count_independent_primary_datasets(),
            "referential_integrity": self.verify_referential_integrity(),
        }
