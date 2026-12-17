"""Section 18.5, MR-465 & MR-466 (EEIL v2): Evidence Independence Ledger and typed dependency graph.

Standing invariant: Estimator multiplicity != Evidence independence (ENT315, MT-067).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EvidenceNodeKind(str, Enum):
    PRIMARY_GWAS = "PRIMARY_GWAS"
    COHORT = "COHORT"
    DISCOVERY_SAMPLE = "DISCOVERY_SAMPLE"
    EXPOSURE_ESTIMATION_SAMPLE = "EXPOSURE_ESTIMATION_SAMPLE"
    OUTCOME_SAMPLE = "OUTCOME_SAMPLE"
    REFERENCE_PANEL = "REFERENCE_PANEL"
    MOLECULAR_DATASET = "MOLECULAR_DATASET"
    ESTIMATOR = "ESTIMATOR"
    SENSITIVITY_ANALYSIS = "SENSITIVITY_ANALYSIS"
    RESULT = "RESULT"
    CLAIM = "CLAIM"
    OBLIGATION = "OBLIGATION"


class EvidenceEdgeKind(str, Enum):
    DERIVED_FROM = "DERIVED_FROM"
    USES_REFERENCE = "USES_REFERENCE"
    USES_INSTRUMENTS_SELECTED_BY = "USES_INSTRUMENTS_SELECTED_BY"
    SHARES_PARTICIPANTS = "SHARES_PARTICIPANTS"
    SHARES_CONTROLS = "SHARES_CONTROLS"
    SHARES_VARIANTS = "SHARES_VARIANTS"
    SHARES_ESTIMATION_ERROR = "SHARES_ESTIMATION_ERROR"
    USES_SAME_ASSUMPTION = "USES_SAME_ASSUMPTION"
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    BLOCKED_BY = "BLOCKED_BY"


@dataclass(frozen=True)
class PrimaryEvidenceIdentity:
    """MR-466: Content-addressed evidence identity distinguishing renamed duplicates from independent cohorts."""

    dataset_id: str
    release_id: str
    phenotype_id: str
    cohort_ids: tuple[str, ...]
    sample_definition_hash: str
    summary_statistics_hash: str
    analysis_model_id: str = "default"
    overlap_status: str = "unknown"

    @property
    def canonical_key(self) -> str:
        return f"{self.summary_statistics_hash}:{self.sample_definition_hash}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "release_id": self.release_id,
            "phenotype_id": self.phenotype_id,
            "cohort_ids": list(self.cohort_ids),
            "sample_definition_hash": self.sample_definition_hash,
            "summary_statistics_hash": self.summary_statistics_hash,
            "analysis_model_id": self.analysis_model_id,
            "overlap_status": self.overlap_status,
        }


@dataclass(frozen=True)
class EvidenceView:
    estimator_id: str
    implementation_backend: str
    assumption_family: str
    gwas_source_id: str
    cohort_id: str
    population_id: str
    is_external_replication: bool = False
    evidence_identity: PrimaryEvidenceIdentity | None = None


@dataclass(frozen=True)
class EvidenceGraphEdge:
    source: str
    target: str
    kind: EvidenceEdgeKind

    def to_dict(self) -> dict[str, str]:
        return {"source": self.source, "target": self.target, "kind": self.kind.value}


@dataclass
class EvidenceIndependenceLedger:
    views: list[EvidenceView] = field(default_factory=list)
    edges: list[EvidenceGraphEdge] = field(default_factory=list)

    def register(self, view: EvidenceView) -> None:
        self.views.append(view)
        src_key = view.evidence_identity.canonical_key if view.evidence_identity else view.gwas_source_id
        self.edges.append(
            EvidenceGraphEdge(
                source=f"estimator:{view.estimator_id}",
                target=f"gwas:{src_key}",
                kind=EvidenceEdgeKind.DERIVED_FROM,
            )
        )

    def add_edge(self, source: str, target: str, kind: EvidenceEdgeKind) -> None:
        self.edges.append(EvidenceGraphEdge(source=source, target=target, kind=kind))

    def summary(self) -> dict[str, Any]:
        # Deduplicate renamed files with identical summary_statistics_hash (MR-466, M36)
        source_keys = {
            v.evidence_identity.canonical_key if v.evidence_identity else v.gwas_source_id
            for v in self.views
        }
        verified_independent = {
            v.evidence_identity.canonical_key
            for v in self.views
            if v.evidence_identity is not None and v.evidence_identity.overlap_status == "verified_independence"
        }
        return {
            "schema": "evidence_independence_ledger_v2",
            "n_estimators": len(self.views),
            "n_independent_implementations": len({v.implementation_backend for v in self.views}),
            "n_distinct_assumption_families": len({v.assumption_family for v in self.views}),
            "n_GWAS_sources": len(source_keys),
            "n_independent_cohorts": len({v.cohort_id for v in self.views}),
            "n_independent_populations": len({v.population_id for v in self.views}),
            "n_verified_independent_datasets": len(verified_independent),
            "n_external_replications": len({v.cohort_id for v in self.views if v.is_external_replication}),
            "n_edges": len(self.edges),
            "edges": [e.to_dict() for e in self.edges],
            "invariant": "Estimator multiplicity != Evidence independence",
        }
