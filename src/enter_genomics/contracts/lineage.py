"""Dataset lineage, participant overlap taxonomy, and independent replication accounting (PLAN-003 / PLAN-004).

Permanent invariants:
- High PP.H4 or cross-method triangulation never increments independent replication counts.
- Unknown cohort overlap never counts as verified independent replication.
- Multiple tissues from the same donor cohort or paired biospecimens are dependent, not independent.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

from enter_genomics.contracts.guards import ScientificInvariantError


class OverlapClassification(str, Enum):
    VERIFIED_INDEPENDENT = "VERIFIED_INDEPENDENT"
    KNOWN_PARTIAL_OVERLAP = "KNOWN_PARTIAL_OVERLAP"
    KNOWN_COMPLETE_OVERLAP = "KNOWN_COMPLETE_OVERLAP"
    SHARED_OUTCOME_GWAS = "SHARED_OUTCOME_GWAS"
    SHARED_EXPOSURE_COHORT = "SHARED_EXPOSURE_COHORT"
    PAIRED_BIOSPECIMENS = "PAIRED_BIOSPECIMENS"
    REPEATED_MEASUREMENTS = "REPEATED_MEASUREMENTS"
    DERIVED_FROM_SAME_DATA = "DERIVED_FROM_SAME_DATA"
    UNKNOWN_OVERLAP = "UNKNOWN_OVERLAP"


class ReplicationAxis(str, Enum):
    EXPOSURE_REPLICATION = "EXPOSURE_REPLICATION"
    OUTCOME_REPLICATION = "OUTCOME_REPLICATION"
    COMPLETE_ANALYTICAL_REPLICATION = "COMPLETE_ANALYTICAL_REPLICATION"
    CROSS_TISSUE_CONSISTENCY = "CROSS_TISSUE_CONSISTENCY"
    CROSS_PLATFORM_TRANSPORTABILITY = "CROSS_PLATFORM_TRANSPORTABILITY"
    METHODOLOGICAL_TRIANGULATION = "METHODOLOGICAL_TRIANGULATION"


@dataclass(frozen=True)
class DatasetLineage:
    """Typed lineage record for sample-dependence and replication verification."""

    dataset_id: str
    study_accession: str
    cohort_family: str
    participant_namespace: str
    biospecimen_type: str
    tissue: str
    assay: str
    population: str
    parent_dataset_ids: tuple[str, ...] = ()
    overlap_status: OverlapClassification = OverlapClassification.UNKNOWN_OVERLAP
    content_sha256: str = ""

    def __post_init__(self) -> None:
        if not self.dataset_id.strip() or not self.cohort_family.strip():
            raise ScientificInvariantError("LIN-001", "DatasetLineage requires non-empty dataset_id and cohort_family.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "study_accession": self.study_accession,
            "cohort_family": self.cohort_family,
            "participant_namespace": self.participant_namespace,
            "biospecimen_type": self.biospecimen_type,
            "tissue": self.tissue,
            "assay": self.assay,
            "population": self.population,
            "parent_dataset_ids": list(self.parent_dataset_ids),
            "overlap_status": self.overlap_status.value,
            "content_sha256": self.content_sha256,
        }


@dataclass(frozen=True)
class ReplicationAccounting:
    """Separate accounting of verified independent replication versus consistency/triangulation."""

    n_verified_independent_cohorts: int
    n_unique_cohort_families: int
    n_cross_tissue_entries: int
    n_unknown_overlap_entries: int
    axes_observed: tuple[ReplicationAxis, ...]
    blocked_reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_verified_independent_cohorts": self.n_verified_independent_cohorts,
            "n_unique_cohort_families": self.n_unique_cohort_families,
            "n_cross_tissue_entries": self.n_cross_tissue_entries,
            "n_unknown_overlap_entries": self.n_unknown_overlap_entries,
            "axes_observed": [a.value for a in self.axes_observed],
            "blocked_reasons": list(self.blocked_reasons),
        }


def account_independent_replications(
    lineages: Sequence[DatasetLineage],
    *,
    pp_h4: float | None = None,
) -> ReplicationAccounting:
    """Compute verified independent replication counts strictly from lineage records.

    ``pp_h4`` is accepted only to record methodological triangulation when present;
    it NEVER increments ``n_verified_independent_cohorts`` (PLAN-003).
    """
    verified_families: set[str] = set()
    all_families: set[str] = set()
    tissues_by_family: dict[str, set[str]] = {}
    unknown_count = 0
    blocked: list[str] = []
    axes: set[ReplicationAxis] = set()

    for lin in lineages:
        all_families.add(lin.cohort_family)
        tissues_by_family.setdefault(lin.cohort_family, set()).add(lin.tissue)
        if lin.overlap_status is OverlapClassification.VERIFIED_INDEPENDENT:
            verified_families.add(lin.cohort_family)
        elif lin.overlap_status is OverlapClassification.UNKNOWN_OVERLAP:
            unknown_count += 1
            blocked.append(f"{lin.dataset_id}: UNKNOWN_OVERLAP cannot increment independent replication.")
        else:
            blocked.append(f"{lin.dataset_id}: {lin.overlap_status.value} is dependent.")

    cross_tissue = sum(max(0, len(ts) - 1) for ts in tissues_by_family.values())
    if cross_tissue > 0:
        axes.add(ReplicationAxis.CROSS_TISSUE_CONSISTENCY)
    if len(verified_families) >= 2:
        axes.add(ReplicationAxis.EXPOSURE_REPLICATION)
    if pp_h4 is not None:
        axes.add(ReplicationAxis.METHODOLOGICAL_TRIANGULATION)

    return ReplicationAccounting(
        n_verified_independent_cohorts=len(verified_families),
        n_unique_cohort_families=len(all_families),
        n_cross_tissue_entries=cross_tissue,
        n_unknown_overlap_entries=unknown_count,
        axes_observed=tuple(sorted(axes, key=lambda a: a.value)),
        blocked_reasons=tuple(blocked),
    )
