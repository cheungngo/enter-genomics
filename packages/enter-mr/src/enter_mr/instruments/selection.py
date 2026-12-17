"""MR-201 & MR-202: Registered instrument selection and Winner's curse ledger.

Changing an outcome dataset must never alter exposure-only instrument selection (MT-059, ENT305).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np
from scipy import stats

from enter_mr.ingest.schema import AssociationRecord, SumstatsTable
from enter_mr.numerical.linalg import canonical_sha256


class InstrumentSelectionMode(str, Enum):
    INDEPENDENT_GWAS = "independent_gwas"
    THREE_SAMPLE = "three_sample"
    LD_CLUMPED = "ld_clumped"
    CONDITIONAL_ASSOCIATIONS = "conditional_associations"
    CIS_REGION = "cis_region"
    GENOME_WIDE_MODEL = "genome_wide_model"
    FINE_MAPPED = "fine_mapped"
    EXTERNALLY_REGISTERED = "externally_registered"


@dataclass(frozen=True)
class SelectionPolicy:
    mode: InstrumentSelectionMode
    p_threshold: float = 5e-8
    min_f_statistic: float = 10.0
    freeze_before_outcome: bool = True
    ld_r2_threshold: float | None = None
    discovery_cohort_id: str = ""
    estimation_cohort_id: str = ""

    def policy_digest(self) -> str:
        return canonical_sha256(
            {
                "mode": self.mode.value,
                "p_threshold": self.p_threshold,
                "min_f_statistic": self.min_f_statistic,
                "freeze_before_outcome": self.freeze_before_outcome,
                "ld_r2_threshold": self.ld_r2_threshold,
                "discovery_cohort_id": self.discovery_cohort_id,
                "estimation_cohort_id": self.estimation_cohort_id,
            }
        )


@dataclass(frozen=True)
class SelectionHistory:
    mode: InstrumentSelectionMode
    policy_digest: str
    selection_dataset_id: str
    n_candidates: int
    n_selected: int
    fraction_selected: float
    near_threshold_fraction: float
    discovery_estimation_overlap: str
    outcome_accessed: bool
    selected_keys: tuple[str, ...]
    excluded_counts: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode.value,
            "policy_digest": self.policy_digest,
            "selection_dataset_id": self.selection_dataset_id,
            "n_candidates": self.n_candidates,
            "n_selected": self.n_selected,
            "fraction_selected": self.fraction_selected,
            "near_threshold_fraction": self.near_threshold_fraction,
            "discovery_estimation_overlap": self.discovery_estimation_overlap,
            "outcome_accessed": self.outcome_accessed,
            "selected_keys": list(self.selected_keys),
            "excluded_counts": dict(self.excluded_counts),
        }


def _record_p_value(rec: AssociationRecord) -> float:
    if rec.p_value is not None:
        return rec.p_value
    z = abs(rec.beta / rec.standard_error)
    return float(2.0 * stats.norm.sf(z))


def select_instruments_exposure_only(
    exposure_discovery: SumstatsTable,
    policy: SelectionPolicy,
) -> tuple[SumstatsTable, SelectionHistory]:
    """Select instruments strictly from exposure discovery data with zero outcome access (MT-059)."""
    exposure_discovery.validate()
    selected: list[AssociationRecord] = []
    excluded: dict[str, int] = {}
    near_thresh = 0

    for rec in exposure_discovery.records:
        p = _record_p_value(rec)
        f_stat = (rec.beta / rec.standard_error) ** 2
        if p > policy.p_threshold:
            excluded["above_p_threshold"] = excluded.get("above_p_threshold", 0) + 1
            continue
        if f_stat < policy.min_f_statistic:
            excluded["below_min_f"] = excluded.get("below_min_f", 0) + 1
            continue
        selected.append(rec)
        if p > policy.p_threshold * 0.1:
            near_thresh += 1

    n_cand = len(exposure_discovery.records)
    n_sel = len(selected)
    overlap_desc = (
        "disjoint_three_sample"
        if (
            policy.discovery_cohort_id
            and policy.estimation_cohort_id
            and policy.discovery_cohort_id != policy.estimation_cohort_id
        )
        else "same_or_unverified_discovery_estimation"
    )
    history = SelectionHistory(
        mode=policy.mode,
        policy_digest=policy.policy_digest(),
        selection_dataset_id=exposure_discovery.metadata.cohort_id,
        n_candidates=n_cand,
        n_selected=n_sel,
        fraction_selected=float(n_sel / n_cand) if n_cand > 0 else 0.0,
        near_threshold_fraction=float(near_thresh / n_sel) if n_sel > 0 else 0.0,
        discovery_estimation_overlap=overlap_desc,
        outcome_accessed=False,
        selected_keys=tuple(r.variant.canonical_key for r in selected),
        excluded_counts=excluded,
    )
    return SumstatsTable(metadata=exposure_discovery.metadata, records=tuple(selected)), history
