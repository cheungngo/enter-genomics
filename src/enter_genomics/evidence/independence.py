"""Evidence Independence Graph (ENTER-SIS 4.0 / Section 4.3).

Prevents composite GWAS (e.g. mvAge derived from lifespan/healthspan/longevity)
and shared-control biobank traits (e.g. multiple BioBank Japan phenotypes) from
being falsely counted as independent participant replications.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class DependenceRelation(str, Enum):
    SAME_SAMPLE = "SAME_SAMPLE"
    PARTIAL_SAMPLE_OVERLAP = "PARTIAL_SAMPLE_OVERLAP"
    SHARED_CONTROLS = "SHARED_CONTROLS"
    DERIVED_FROM = "DERIVED_FROM"
    SAME_QTL_RESOURCE = "SAME_QTL_RESOURCE"
    SAME_LD_REFERENCE = "SAME_LD_REFERENCE"
    SAME_LOCUS = "SAME_LOCUS"
    SAME_ESTIMAND = "SAME_ESTIMAND"
    CROSS_PHENOTYPE = "CROSS_PHENOTYPE"
    INDEPENDENCE_UNKNOWN = "INDEPENDENCE_UNKNOWN"
    INDEPENDENT_CONFIRMED = "INDEPENDENT_CONFIRMED"


_NON_INDEPENDENT_RELATIONS = frozenset({
    DependenceRelation.SAME_SAMPLE,
    DependenceRelation.PARTIAL_SAMPLE_OVERLAP,
    DependenceRelation.SHARED_CONTROLS,
    DependenceRelation.DERIVED_FROM,
})


@dataclass(frozen=True)
class DatasetNode:
    dataset_id: str
    ancestry: str
    biobank_source: str
    phenotype: str
    is_composite: bool = False


@dataclass(frozen=True)
class DependenceEdge:
    source_id: str
    target_id: str
    relation: DependenceRelation
    rationale: str = ""


@dataclass
class EvidenceIndependenceGraph:
    """Explicit dependency graph separating dataset counts from independent participant sets."""

    nodes: dict[str, DatasetNode] = field(default_factory=dict)
    edges: list[DependenceEdge] = field(default_factory=list)

    def add_dataset(self, node: DatasetNode) -> None:
        self.nodes[node.dataset_id] = node

    def add_relation(
        self,
        source_id: str,
        target_id: str,
        relation: DependenceRelation,
        rationale: str = "",
    ) -> None:
        if source_id not in self.nodes or target_id not in self.nodes:
            raise KeyError(f"Both '{source_id}' and '{target_id}' must be registered datasets.")
        self.edges.append(DependenceEdge(source_id, target_id, relation, rationale))

    def summarize_ancestry(self, ancestry: str) -> dict[str, Any]:
        """Summarize association datasets, biobank sources, and known dependencies without collapsing to one count."""
        anc_nodes = [n for n in self.nodes.values() if n.ancestry.upper() == ancestry.upper()]
        ids = {n.dataset_id for n in anc_nodes}
        rel_edges = [e for e in self.edges if e.source_id in ids and e.target_id in ids]

        biobanks = sorted({n.biobank_source for n in anc_nodes if n.biobank_source})
        has_composite = any(n.is_composite for n in anc_nodes) or any(
            e.relation == DependenceRelation.DERIVED_FROM for e in rel_edges
        )
        has_shared_controls = any(e.relation == DependenceRelation.SHARED_CONTROLS for e in rel_edges)
        has_overlap = any(e.relation in _NON_INDEPENDENT_RELATIONS for e in rel_edges)

        # Only report a confirmed independent participant count if EVERY pair is explicitly INDEPENDENT_CONFIRMED.
        confirmed_pairs = {
            frozenset((e.source_id, e.target_id))
            for e in rel_edges
            if e.relation == DependenceRelation.INDEPENDENT_CONFIRMED
        }
        n = len(anc_nodes)
        all_pairs_confirmed = n <= 1 or len(confirmed_pairs) == (n * (n - 1)) // 2

        return {
            "ancestry": ancestry.upper(),
            "association_datasets": n,
            "biobank_sources": len(biobanks),
            "independent_participant_sets": n if all_pairs_confirmed and not has_overlap else "UNKNOWN",
            "known_composite_dependencies": "PRESENT" if has_composite else "NONE_DECLARED",
            "shared_control_dependence": "PRESENT" if has_shared_controls else "NONE_DECLARED",
            "bar_increment": BAR_INCREMENT,
        }
