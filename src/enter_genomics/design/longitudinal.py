"""Longitudinal study design contracts, paired-difference ANCOVA, and arm-contrast separation (PLAN-025 / Section 14).

Prevents treating within-arm change as comparative treatment superiority and
models within-subject dependence in split-body and paired longitudinal designs.
"""

from __future__ import annotations

import math
from enum import Enum
from typing import Any, Sequence

import numpy as np
from scipy import stats

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


class StudyDesignKind(str, Enum):
    INDEPENDENT_CASE_CONTROL = "INDEPENDENT_CASE_CONTROL"
    PAIRED_CASE_CONTROL = "PAIRED_CASE_CONTROL"
    REPEATED_MEASURES = "REPEATED_MEASURES"
    PARALLEL_ARM_RANDOMIZED = "PARALLEL_ARM_RANDOMIZED"
    SPLIT_BODY_RANDOMIZED = "SPLIT_BODY_RANDOMIZED"
    OBSERVATIONAL_LONGITUDINAL = "OBSERVATIONAL_LONGITUDINAL"
    MATCHED_MULTI_TISSUE = "MATCHED_MULTI_TISSUE"
    CROSS_COHORT_COMPARISON = "CROSS_COHORT_COMPARISON"


def paired_difference_ancova(
    *,
    subject_ids: Sequence[str],
    baseline_treat: Sequence[float],
    followup_treat: Sequence[float],
    baseline_ctrl: Sequence[float],
    followup_ctrl: Sequence[float],
    design: StudyDesignKind = StudyDesignKind.SPLIT_BODY_RANDOMIZED,
) -> dict[str, Any]:
    """Paired-difference ANCOVA modeling within-subject dependence for split-body/paired trials.

    Computes within-subject delta_i = (followup_treat - baseline_treat) - (followup_ctrl - baseline_ctrl)
    regressed on centered baseline difference (baseline_treat - baseline_ctrl).
    """
    n = len(subject_ids)
    bt = np.asarray(baseline_treat, dtype=float)
    ft = np.asarray(followup_treat, dtype=float)
    bc = np.asarray(baseline_ctrl, dtype=float)
    fc = np.asarray(followup_ctrl, dtype=float)
    if not (bt.size == ft.size == bc.size == fc.size == n):
        raise ScientificInvariantError("DES-001", "All paired longitudinal arrays must match subject_ids length.")
    if len(set(subject_ids)) != n:
        raise ScientificInvariantError("DES-002", "Duplicate subject_ids detected in paired_difference_ancova.")

    mask = np.isfinite(bt) & np.isfinite(ft) & np.isfinite(bc) & np.isfinite(fc)
    n_complete = int(np.sum(mask))
    n_missing_pairs = n - n_complete
    if n_complete < 4:
        return {
            "design": design.value,
            "treatment_effect": Lifted.missing(
                MissingReason.INSUFFICIENT_DONORS,
                source_engine="enter-genomics.design",
                operation_id="paired_difference_ancova",
                stage="sample_size_check",
                detail=f"Need >= 4 complete subject pairs; observed {n_complete}.",
            ),
            "n_complete_pairs": n_complete,
            "n_missing_pairs": n_missing_pairs,
        }

    delta_treat = ft[mask] - bt[mask]
    delta_ctrl = fc[mask] - bc[mask]
    y = delta_treat - delta_ctrl
    base_diff = bt[mask] - bc[mask]
    base_diff_c = base_diff - np.mean(base_diff)

    X = np.column_stack([np.ones(n_complete), base_diff_c])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    df = n_complete - 2
    s2 = float(np.sum(resid * resid) / df)
    xtx_inv = np.linalg.pinv(X.T @ X)
    se_intercept = math.sqrt(max(0.0, s2 * float(xtx_inv[0, 0])))
    if se_intercept <= 0.0:
        return {
            "design": design.value,
            "treatment_effect": Lifted.observed(float(beta[0])),
            "se": Lifted.missing(
                MissingReason.ZERO_DENOMINATOR,
                source_engine="enter-genomics.design",
                operation_id="paired_difference_ancova",
                stage="variance_check",
                detail="Degenerate zero residual variance in paired ANCOVA.",
            ),
            "n_complete_pairs": n_complete,
            "n_missing_pairs": n_missing_pairs,
        }
    t_stat = float(beta[0] / se_intercept)
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df=df))
    return {
        "design": design.value,
        "treatment_effect": Lifted.observed(float(beta[0])),
        "se": Lifted.observed(se_intercept),
        "t_stat": t_stat,
        "p_value": p_val,
        "df": df,
        "n_complete_pairs": n_complete,
        "n_missing_pairs": n_missing_pairs,
    }


def separate_within_vs_between_arm(
    *,
    arm_a_change: float,
    arm_a_p: float,
    arm_b_change: float,
    arm_b_p: float,
    between_arm_p: float,
    assignment_verified_randomized: bool = False,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Enforce strict separation between within-arm change and between-arm comparative superiority."""
    within_a_sig = arm_a_p < alpha
    within_b_sig = arm_b_p < alpha
    between_sig = between_arm_p < alpha

    if between_sig and assignment_verified_randomized:
        comparative_claim = "COMPARATIVE_DIFFERENCE_SUPPORTED_WITHIN_TRIAL"
    elif between_sig:
        comparative_claim = "OBSERVATIONAL_BETWEEN_ARM_DIFFERENCE_ONLY"
    else:
        comparative_claim = "COMPARATIVE_TREATMENT_EFFECT_NOT_ESTABLISHED"

    return {
        "arm_a_change": arm_a_change,
        "arm_a_within_significant": within_a_sig,
        "arm_b_change": arm_b_change,
        "arm_b_within_significant": within_b_sig,
        "between_arm_p": between_arm_p,
        "between_arm_significant": between_sig,
        "assignment_verified_randomized": assignment_verified_randomized,
        "comparative_superiority_supported": bool(between_sig and assignment_verified_randomized),
        "comparative_claim_ceiling": comparative_claim,
    }
