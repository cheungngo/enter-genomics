"""MR-103: Sample overlap graph and cohort dependency tracking."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CohortRole(str, Enum):
    DISCOVERY_GWAS = "discovery_gwas"
    EXPOSURE_ESTIMATION_GWAS = "exposure_estimation_gwas"
    OUTCOME_GWAS = "outcome_gwas"
    MOLECULAR_QTL = "molecular_qtl"
    LD_REFERENCE_PANEL = "ld_reference_panel"
    REPLICATION_GWAS = "replication_gwas"
    FAMILY_GWAS = "family_gwas"


class OverlapState(str, Enum):
    VERIFIED_DISJOINT = "VERIFIED_DISJOINT"
    VERIFIED_PARTIAL_OVERLAP = "VERIFIED_PARTIAL_OVERLAP"
    VERIFIED_COMPLETE_OVERLAP = "VERIFIED_COMPLETE_OVERLAP"
    ESTIMATED_OVERLAP = "ESTIMATED_OVERLAP"
    UNKNOWN_OVERLAP = "UNKNOWN_OVERLAP"
    CONFLICTING_METADATA = "CONFLICTING_METADATA"


@dataclass(frozen=True)
class CohortNode:
    cohort_id: str
    role: CohortRole
    sample_size: int | None = None
    ancestry: str = "unspecified"
    source_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "cohort_id": self.cohort_id,
            "role": self.role.value,
            "sample_size": self.sample_size,
            "ancestry": self.ancestry,
            "source_digest": self.source_digest,
        }


@dataclass(frozen=True)
class OverlapEdge:
    cohort_a: str
    cohort_b: str
    state: OverlapState
    estimated_sampling_correlation: float | None = None
    provenance: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "cohort_a": self.cohort_a,
            "cohort_b": self.cohort_b,
            "state": self.state.value,
            "estimated_sampling_correlation": self.estimated_sampling_correlation,
            "provenance": self.provenance,
        }


@dataclass
class SampleOverlapGraph:
    """Tracks cohort nodes and pairwise overlap states without assuming disjointness (ENT304)."""

    nodes: dict[str, CohortNode] = field(default_factory=dict)
    edges: dict[tuple[str, str], OverlapEdge] = field(default_factory=dict)

    def add_node(self, node: CohortNode) -> None:
        self.nodes[node.cohort_id] = node

    def _edge_key(self, a: str, b: str) -> tuple[str, str]:
        return (a, b) if a <= b else (b, a)

    def set_overlap(
        self,
        cohort_a: str,
        cohort_b: str,
        state: OverlapState,
        *,
        estimated_sampling_correlation: float | None = None,
        provenance: str = "",
    ) -> None:
        key = self._edge_key(cohort_a, cohort_b)
        if cohort_a == cohort_b and state == OverlapState.VERIFIED_DISJOINT:
            raise ValueError("Identical cohort cannot be marked VERIFIED_DISJOINT (CONFLICTING_METADATA).")
        self.edges[key] = OverlapEdge(
            cohort_a=key[0],
            cohort_b=key[1],
            state=state,
            estimated_sampling_correlation=estimated_sampling_correlation,
            provenance=provenance,
        )

    def get_overlap(self, cohort_a: str, cohort_b: str) -> OverlapState:
        if cohort_a == cohort_b:
            return OverlapState.VERIFIED_COMPLETE_OVERLAP
        edge = self.edges.get(self._edge_key(cohort_a, cohort_b))
        if edge is None:
            return OverlapState.UNKNOWN_OVERLAP
        return edge.state

    def is_verified_independent(self, cohort_a: str, cohort_b: str) -> bool:
        """Returns True ONLY if explicitly verified disjoint (ENT304, MT-058)."""
        return self.get_overlap(cohort_a, cohort_b) == OverlapState.VERIFIED_DISJOINT

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": {k: v.to_dict() for k, v in self.nodes.items()},
            "edges": [e.to_dict() for e in self.edges.values()],
        }
