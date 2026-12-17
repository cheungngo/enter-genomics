"""Stage 4: Reference-first robust pleiotropy adapters (MR-501–MR-505) and native debiased IVW.

Strictly enforces Section 22.1 & ENT314: never labels a simplified approximation as an official backend.
"""

from __future__ import annotations

import math
import shutil
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import stats

from enter_mr.contracts.assumptions import AssumptionLedger
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import ConfidenceSet, IdentificationStatus
from enter_mr.contracts.missingness import Lifted, MissingReason
from enter_mr.contracts.results import (
    ExecutionWitness,
    ImplementationKind,
    MRResult,
    WitnessExecutionStatus,
)
from enter_mr.instruments.strength import compute_instrument_strength
from enter_mr.numerical.linalg import canonical_sha256


@dataclass(frozen=True)
class CMLResult:
    effect: Lifted[float]
    uncertainty: Lifted[float]
    selected_invalid_count: int | None
    selection_criterion: str
    invalid_instrument_label: str
    perturbation_success_rate: float | None
    convergence: str
    implementation_kind: ImplementationKind
    execution_witness: ExecutionWitness

    def to_dict(self) -> dict[str, Any]:
        return {
            "effect": self.effect.to_dict(),
            "uncertainty": self.uncertainty.to_dict(),
            "selected_invalid_count": self.selected_invalid_count,
            "selection_criterion": self.selection_criterion,
            "invalid_instrument_label": self.invalid_instrument_label,
            "perturbation_success_rate": self.perturbation_success_rate,
            "convergence": self.convergence,
            "implementation_kind": self.implementation_kind.value,
            "execution_witness": self.execution_witness.to_dict(),
        }


def debiased_ivw(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    level: float = 0.95,
) -> MRResult:
    """Native debiased IVW (Ye et al., 2021) accounting for weak-instrument attenuation."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()

    if g.size < 2:
        return MRResult(
            method_id="debiased_ivw",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >= 2 instruments"),
            standard_error=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >= 2 instruments"),
            p_value=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >= 2 instruments"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="debiased_ivw"),
            identification=IdentificationStatus.INSUFFICIENT_INFORMATION,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    w = 1.0 / (se_G ** 2)
    denom = float(np.sum(w * (g ** 2 - se_g ** 2)))
    if denom <= 1e-12:
        return MRResult(
            method_id="debiased_ivw",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.WEAK_CONDITIONAL_STRENGTH, "Debiased denominator <= 0"),
            standard_error=Lifted.missing(MissingReason.WEAK_CONDITIONAL_STRENGTH, "Debiased denominator <= 0"),
            p_value=Lifted.missing(MissingReason.WEAK_CONDITIONAL_STRENGTH, "Debiased denominator <= 0"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="debiased_ivw"),
            identification=IdentificationStatus.WEAKLY_IDENTIFIED,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    theta = float(np.sum(w * g * G) / denom)
    var_num = float(np.sum((w ** 2) * ((se_G ** 2) * (g ** 2) + (theta ** 2) * (se_g ** 2) * (g ** 2 + se_g ** 2))))
    se_theta = math.sqrt(max(var_num, 1e-18)) / denom
    p_val = float(2.0 * stats.norm.sf(abs(theta / se_theta)))
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    cset = ConfidenceSet.bounded(theta - z_crit * se_theta, theta + z_crit * se_theta, level=level, method="debiased_ivw")
    strength = compute_instrument_strength(g, se_g)

    return MRResult(
        method_id="debiased_ivw",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(theta),
        standard_error=Lifted.observed(se_theta),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS,
        assumptions=assumptions,
        instrument_strength=strength.to_dict(),
        claim_ceiling="CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS",
    )


def _reference_backend_unavailable(
    method_id: str,
    r_package: str,
    estimand: EstimandContract,
    input_digest: str,
    detail: str,
) -> MRResult:
    witness = ExecutionWitness(
        operation=f"robust.{method_id}",
        requested_backend=f"R::{r_package}",
        resolved_backend="none",
        execution_status=WitnessExecutionStatus.UNAVAILABLE,
        fallback_used=False,
        input_digest=input_digest,
        output_digest=canonical_sha256({"status": "REFERENCE_BACKEND_UNAVAILABLE"}),
        reference_validation="NOT_RUN",
    )
    return MRResult(
        method_id=method_id,
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        estimand=estimand,
        effect=Lifted.missing(MissingReason.REFERENCE_BACKEND_UNAVAILABLE, detail),
        standard_error=Lifted.missing(MissingReason.REFERENCE_BACKEND_UNAVAILABLE, detail),
        p_value=Lifted.missing(MissingReason.REFERENCE_BACKEND_UNAVAILABLE, detail),
        confidence_set=ConfidenceSet.unavailable(method=method_id, note=detail),
        identification=IdentificationStatus.OUTSIDE_VALIDATED_SCOPE,
        assumptions=AssumptionLedger.default_classical(),
        execution_witness=witness,
        claim_ceiling="NOT_IDENTIFIED",
    )


def run_mr_cml_reference(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    dp: bool = True,
) -> CMLResult:
    """MR-501: Reference-first MR-cML / MR-cML-DP adapter returning typed missingness if R backend is absent."""
    in_digest = canonical_sha256(
        {"gamma": np.asarray(gamma).tolist(), "Gamma": np.asarray(Gamma).tolist(), "dp": dp}
    )
    rscript = shutil.which("Rscript")
    detail = (
        "Official R package MRcML is not configured/installed in this standalone environment."
        if rscript is None
        else "Official R package MRcML execution requires explicit reference profile."
    )
    witness = ExecutionWitness(
        operation="robust.mr_cml_dp" if dp else "robust.mr_cml",
        requested_backend="R::MRcML",
        resolved_backend="none",
        execution_status=WitnessExecutionStatus.UNAVAILABLE,
        fallback_used=False,
        input_digest=in_digest,
        output_digest=canonical_sha256({"status": "REFERENCE_BACKEND_UNAVAILABLE"}),
        reference_validation="NOT_RUN",
    )
    return CMLResult(
        effect=Lifted.missing(MissingReason.REFERENCE_BACKEND_UNAVAILABLE, detail),
        uncertainty=Lifted.missing(MissingReason.REFERENCE_BACKEND_UNAVAILABLE, detail),
        selected_invalid_count=None,
        selection_criterion="BIC_DP" if dp else "BIC",
        invalid_instrument_label="MODEL_SELECTED_INVALID_INSTRUMENT",
        perturbation_success_rate=None,
        convergence="BACKEND_UNAVAILABLE",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        execution_witness=witness,
    )


def run_cause_adapter(
    estimand: EstimandContract,
    *,
    n_genome_wide_variants: int,
) -> MRResult:
    """MR-502: CAUSE reference adapter enforcing genome-wide variant universe contract."""
    if n_genome_wide_variants < 10_000:
        raise ValueError(
            "CAUSE requires genome-wide summary statistics; preselected instruments alone are rejected (MR-502)."
        )
    return _reference_backend_unavailable(
        "cause",
        "cause",
        estimand,
        canonical_sha256({"n_variants": n_genome_wide_variants}),
        "Official R package cause is not available in standalone NumPy/SciPy mode.",
    )


def run_mr_apss_adapter(
    estimand: EstimandContract,
    *,
    n_genome_wide_variants: int,
) -> MRResult:
    """MR-503: MR-APSS reference adapter rejecting preselected-only instrument lists."""
    if n_genome_wide_variants < 10_000:
        raise ValueError(
            "MR-APSS requires genome-wide summary statistics for foreground-background estimation (MR-503)."
        )
    return _reference_backend_unavailable(
        "mr_apss",
        "MRAPSS",
        estimand,
        canonical_sha256({"n_variants": n_genome_wide_variants}),
        "Official R package MRAPSS is not available in standalone NumPy/SciPy mode.",
    )


def run_mraid_adapter(
    estimand: EstimandContract,
    *,
    exposure_ld_digest: str,
    outcome_ld_digest: str,
) -> MRResult:
    """MR-504: MRAID reference adapter distinguishing exposure and outcome LD references."""
    if not exposure_ld_digest or not outcome_ld_digest:
        raise ValueError("MRAID requires explicit exposure and outcome LD reference digests (MR-504).")
    return _reference_backend_unavailable(
        "mraid",
        "MRAID",
        estimand,
        canonical_sha256({"exp_ld": exposure_ld_digest, "out_ld": outcome_ld_digest}),
        "Official R package MRAID is not available in standalone NumPy/SciPy mode.",
    )


def run_mrbee_adapter(
    estimand: EstimandContract,
    *,
    measurement_error_cov_digest: str,
) -> MRResult:
    """MR-505: MRBEE reference adapter requiring explicit measurement-error covariance provenance."""
    if not measurement_error_cov_digest:
        raise ValueError("MRBEE requires explicit measurement-error covariance provenance (MR-505).")
    return _reference_backend_unavailable(
        "mrbee",
        "MRBEE",
        estimand,
        canonical_sha256({"cov": measurement_error_cov_digest}),
        "Official R package MRBEE is not available in standalone NumPy/SciPy mode.",
    )


def convert_cml_to_mr_result(
    cml: CMLResult,
    estimand: EstimandContract,
    identification: IdentificationStatus,
    *,
    p_value: Lifted[float] | None = None,
    confidence_set: ConfidenceSet | None = None,
) -> MRResult:
    """MR-406: Method-specific MR-cML converter.

    Strictly forbids reusing IVW's confidence set or assumptions, and never maps
    cml.uncertainty (standard error) into p_value.
    """
    assumptions = AssumptionLedger.default_cml()
    if cml.effect.is_missing or cml.uncertainty.is_missing:
        reason = cml.effect.reason or MissingReason.REFERENCE_BACKEND_UNAVAILABLE
        detail = cml.effect.detail or "MR-cML reference backend unavailable."
        return MRResult(
            method_id="mr_cml",
            implementation_kind=cml.implementation_kind,
            estimand=estimand,
            effect=Lifted.missing(reason, detail),
            standard_error=Lifted.missing(reason, detail),
            p_value=Lifted.missing(reason, detail),
            confidence_set=ConfidenceSet.unavailable(reason, detail),
            identification=identification,
            assumptions=assumptions,
            execution_witness=cml.execution_witness,
            claim_ceiling="NOT_IDENTIFIED",
            diagnostics={
                "selection_criterion": cml.selection_criterion,
                "convergence": cml.convergence,
                "selected_invalid_count": cml.selected_invalid_count,
                "perturbation_success_rate": cml.perturbation_success_rate,
            },
        )

    beta = cml.effect.unwrap()
    se = cml.uncertainty.unwrap()
    if se <= 0.0:
        return MRResult(
            method_id="mr_cml",
            implementation_kind=cml.implementation_kind,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "Non-positive MR-cML standard error."),
            standard_error=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "Non-positive MR-cML standard error."),
            p_value=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "Non-positive MR-cML standard error."),
            confidence_set=ConfidenceSet.unavailable(MissingReason.OPTIMIZER_FAILED, "Non-positive MR-cML SE."),
            identification=identification,
            assumptions=assumptions,
            execution_witness=cml.execution_witness,
            claim_ceiling="NOT_IDENTIFIED",
        )

    z = beta / se
    computed_p = p_value if p_value is not None else Lifted.observed(float(2.0 * stats.norm.sf(abs(z))))
    z_crit = float(stats.norm.ppf(0.975))
    computed_cs = (
        confidence_set
        if confidence_set is not None
        else ConfidenceSet.bounded(beta - z_crit * se, beta + z_crit * se)
    )
    ceiling = (
        "MODEL_CONDITIONAL_CAUSAL_COMPATIBLE"
        if identification == IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        else "NOT_IDENTIFIED"
    )
    return MRResult(
        method_id="mr_cml",
        implementation_kind=cml.implementation_kind,
        estimand=estimand,
        effect=cml.effect,
        standard_error=cml.uncertainty,
        p_value=computed_p,
        confidence_set=computed_cs,
        identification=identification,
        assumptions=assumptions,
        execution_witness=cml.execution_witness,
        claim_ceiling=ceiling,
        diagnostics={
            "selection_criterion": cml.selection_criterion,
            "convergence": cml.convergence,
            "selected_invalid_count": cml.selected_invalid_count,
            "perturbation_success_rate": cml.perturbation_success_rate,
        },
    )
