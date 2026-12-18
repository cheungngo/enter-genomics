"""Subject-aware predictive validation, noninferiority, ROC degeneracy, and feature leakage audits (PLAN-022..024).

Directly addresses Study 103E-E and 103E-F validation defects:
- Subject-overlap detection across train/test splits
- Explicit distinction between FROZEN_INDUCTIVE vs UNSUPERVISED_TARGET_ADAPTATION vs PARTIAL_FEATURE_TRANSFER
- Formal one-sided noninferiority testing against a prespecified margin (rejecting point-estimate-only H14 claims)
- Degenerate ROC-AUC / DeLong variance flagging (never reporting [1.000, 1.000] or p_delong=1.0 on nonzero diff)
- Feature & deconvolution-target leakage audit (detecting AMP/barrier and NNLS signature overlap)
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable, Sequence

import numpy as np
from scipy import stats

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


class ValidationMode(str, Enum):
    FROZEN_INDUCTIVE = "FROZEN_INDUCTIVE"
    UNSUPERVISED_TARGET_ADAPTATION = "UNSUPERVISED_TARGET_ADAPTATION"
    EXTERNAL_FEATURE_PANEL_REFIT = "EXTERNAL_FEATURE_PANEL_REFIT"
    NESTED_INTERNAL_VALIDATION = "NESTED_INTERNAL_VALIDATION"
    PARTIAL_FEATURE_TRANSFER = "PARTIAL_FEATURE_TRANSFER"
    EXPLORATORY_CROSS_MODAL_TRANSFER = "EXPLORATORY_CROSS_MODAL_TRANSFER"


def _subject_digest(subject_ids: Iterable[str]) -> str:
    joined = "|".join(sorted(set(str(s) for s in subject_ids)))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class SubjectAwareEvaluationReport:
    """Mandatory subject-aware evaluation metadata preventing repeated-visit leakage."""

    mode: ValidationMode
    n_samples: int
    n_unique_subjects: int
    n_positive_subjects: int
    n_negative_subjects: int
    n_features_expected: int
    n_features_observed: int
    training_subject_digest: str
    evaluation_subject_digest: str
    verified_subject_overlap: int
    restandardized_on_target: bool = False

    def __post_init__(self) -> None:
        if self.verified_subject_overlap > 0 and self.mode in {
            ValidationMode.FROZEN_INDUCTIVE,
            ValidationMode.NESTED_INTERNAL_VALIDATION,
        }:
            raise ScientificInvariantError(
                "VAL-LEAK-001",
                f"Detected {self.verified_subject_overlap} overlapping subjects between training and evaluation splits.",
            )
        if self.restandardized_on_target and self.mode is ValidationMode.FROZEN_INDUCTIVE:
            raise ScientificInvariantError(
                "VAL-MODE-001",
                "restandardized_on_target=True cannot be labeled FROZEN_INDUCTIVE; use UNSUPERVISED_TARGET_ADAPTATION.",
            )
        if self.n_features_observed < self.n_features_expected and self.mode is ValidationMode.FROZEN_INDUCTIVE:
            raise ScientificInvariantError(
                "VAL-PANEL-001",
                f"Only {self.n_features_observed}/{self.n_features_expected} features observed; "
                "classify as PARTIAL_FEATURE_TRANSFER rather than FROZEN_INDUCTIVE.",
            )

    @classmethod
    def audit_splits(
        cls,
        *,
        train_subjects: Sequence[str],
        eval_subjects: Sequence[str],
        eval_labels: Sequence[int],
        expected_features: Sequence[str],
        observed_features: Iterable[str],
        requested_mode: ValidationMode,
        restandardized_on_target: bool = False,
    ) -> "SubjectAwareEvaluationReport":
        train_set = set(str(s) for s in train_subjects)
        eval_set = set(str(s) for s in eval_subjects)
        overlap = len(train_set & eval_set)
        pos_subj = {str(s) for s, y in zip(eval_subjects, eval_labels) if int(y) == 1}
        neg_subj = {str(s) for s, y in zip(eval_subjects, eval_labels) if int(y) == 0}
        obs_count = len(set(expected_features) & set(observed_features))
        return cls(
            mode=requested_mode,
            n_samples=len(eval_subjects),
            n_unique_subjects=len(eval_set),
            n_positive_subjects=len(pos_subj),
            n_negative_subjects=len(neg_subj),
            n_features_expected=len(expected_features),
            n_features_observed=obs_count,
            training_subject_digest=_subject_digest(train_set),
            evaluation_subject_digest=_subject_digest(eval_set),
            verified_subject_overlap=overlap,
            restandardized_on_target=restandardized_on_target,
        )


def noninferiority_test(
    *,
    delta_estimate: float,
    standard_error: float,
    margin: float,
    confidence_level: float = 0.95,
) -> dict[str, Any]:
    """Formal one-sided noninferiority test requiring lower confidence bound > margin (PLAN-024).

    Rejects point-estimate-only rules (e.g. Study E H14 delta=+0.014, SE=0.01274 -> CI [-0.011, 0.039]).
    """
    if standard_error <= 0.0 or not math.isfinite(standard_error) or not math.isfinite(delta_estimate):
        return {
            "noninferiority_established": False,
            "lower_bound": Lifted.missing(
                MissingReason.ZERO_DENOMINATOR,
                source_engine="enter-genomics.validation",
                operation_id="noninferiority_test",
                stage="se_check",
                detail="standard_error must be finite and > 0.",
            ),
            "margin": margin,
        }
    if margin >= 0.0:
        raise ScientificInvariantError("NI-001", f"Noninferiority margin for (reduced - reference) must be < 0; got {margin}.")
    z_crit = float(stats.norm.ppf(confidence_level))
    lower_one_sided = delta_estimate - z_crit * standard_error
    z_two = float(stats.norm.ppf(0.5 + confidence_level / 2.0))
    ci_low = delta_estimate - z_two * standard_error
    ci_high = delta_estimate + z_two * standard_error
    z_stat = (delta_estimate - margin) / standard_error
    p_one_sided = float(stats.norm.sf(z_stat))
    passed = bool(lower_one_sided > margin)
    return {
        "noninferiority_established": passed,
        "delta_estimate": float(delta_estimate),
        "standard_error": float(standard_error),
        "margin": float(margin),
        "lower_one_sided_bound": float(lower_one_sided),
        "ci_two_sided": [float(ci_low), float(ci_high)],
        "p_one_sided": p_one_sided,
        "confidence_level": confidence_level,
    }


def roc_auc_with_degeneracy_flags(
    y_true: Sequence[int],
    y_score: Sequence[float],
    *,
    comparator_auc: float | None = None,
    contrast_var: float | None = None,
) -> dict[str, Any]:
    """Compute ROC-AUC with explicit perfect-separation and degenerate-variance flags (Section 9.4)."""
    yt = np.asarray(y_true, dtype=int)
    ys = np.asarray(y_score, dtype=float)
    pos = ys[yt == 1]
    neg = ys[yt == 0]
    if pos.size == 0 or neg.size == 0:
        return {
            "auc": Lifted.missing(
                MissingReason.INSUFFICIENT_INFORMATION,
                source_engine="enter-genomics.validation",
                operation_id="roc_auc_with_degeneracy_flags",
                stage="class_balance",
                detail="Both positive and negative classes are required for ROC-AUC.",
            ),
            "flags": ["SINGLE_CLASS_ONLY"],
        }

    # Mann-Whitney U equivalence for exact AUC
    comp = (pos[:, None] > neg[None, :]).astype(float) + 0.5 * (pos[:, None] == neg[None, :]).astype(float)
    auc = float(np.mean(comp))
    flags: list[str] = []
    if auc in {0.0, 1.0}:
        flags.append("PERFECT_SAMPLE_SEPARATION")
        flags.append("DEGENERATE_VARIANCE")
        flags.append("UNSTABLE_INTERVAL")
    if pos.size < 15 or neg.size < 15:
        flags.append("SMALL_SAMPLE_UNCERTAINTY")

    out: dict[str, Any] = {
        "auc": Lifted.observed(auc),
        "n_pos": int(pos.size),
        "n_neg": int(neg.size),
        "flags": flags,
        "uncertainty_resolved": "DEGENERATE_VARIANCE" not in flags,
    }
    if comparator_auc is not None:
        diff = auc - float(comparator_auc)
        if contrast_var is not None and contrast_var <= 0.0 and abs(diff) > 0.0:
            out["p_delong"] = Lifted.missing(
                MissingReason.ZERO_DENOMINATOR,
                source_engine="enter-genomics.validation",
                operation_id="roc_auc_with_degeneracy_flags",
                stage="delong_contrast",
                detail="Zero contrast variance with nonzero AUC difference; never return p_delong=1.0.",
            )
            if "DEGENERATE_VARIANCE" not in flags:
                flags.append("DEGENERATE_VARIANCE")
    return out


@dataclass(frozen=True)
class FeatureLeakageReport:
    passed: bool
    direct_feature_overlap: tuple[str, ...]
    deconvolution_target_overlap: tuple[str, ...]
    subject_overlap: tuple[str, ...]
    reasons: tuple[str, ...]


def audit_feature_leakage(
    *,
    signature_a: Iterable[str],
    signature_b: Iterable[str],
    deconvolution_markers: Iterable[str] = (),
    outcome_targets: Iterable[str] = (),
    train_subjects: Iterable[str] = (),
    eval_subjects: Iterable[str] = (),
) -> FeatureLeakageReport:
    """Comprehensive feature, deconvolution-target, and subject-overlap leakage audit (PLAN-022 / Section 8.2)."""
    ov_feat = tuple(sorted(set(signature_a) & set(signature_b)))
    ov_deconv = tuple(sorted(set(deconvolution_markers) & set(outcome_targets)))
    ov_subj = tuple(sorted(set(str(s) for s in train_subjects) & set(str(s) for s in eval_subjects)))
    reasons: list[str] = []
    if ov_feat:
        reasons.append(f"FEATURE_SET_LEAKAGE: {list(ov_feat)}")
    if ov_deconv:
        reasons.append(f"DECONVOLUTION_TARGET_LEAKAGE: {list(ov_deconv)}")
    if ov_subj:
        reasons.append(f"SHARED_PARTICIPANT_BIAS: {len(ov_subj)} overlapping subjects")
    return FeatureLeakageReport(
        passed=len(reasons) == 0,
        direct_feature_overlap=ov_feat,
        deconvolution_target_overlap=ov_deconv,
        subject_overlap=ov_subj,
        reasons=tuple(reasons),
    )
