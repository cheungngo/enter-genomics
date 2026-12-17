"""MR-401: Wald ratio with first-order, delta-method (with C_XY), and exact Fieller confidence sets."""

from __future__ import annotations

import math

from scipy import stats

from enter_mr.contracts.assumptions import AssumptionLedger, AssumptionState
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import ConfidenceSet, ConfidenceSetKind, IdentificationStatus
from enter_mr.contracts.missingness import Lifted, MissingReason
from enter_mr.contracts.results import ImplementationKind, MRResult


def fieller_confidence_set(
    gamma: float,
    se_gamma: float,
    Gamma: float,
    se_Gamma: float,
    *,
    cov_xy: float = 0.0,
    level: float = 0.95,
) -> ConfidenceSet:
    """Exact Fieller confidence set for theta = Gamma / gamma preserving full topology (MR-004, MT-069).

    Solves (Gamma - theta * gamma)^2 <= z^2 * (V_Y + theta^2 * V_X - 2 * theta * C_XY).
    """
    z = float(stats.norm.ppf(0.5 + 0.5 * level))
    z2 = z * z
    vx = se_gamma * se_gamma
    vy = se_Gamma * se_Gamma

    # Quadratic A * theta^2 + B * theta + C <= 0
    A = gamma * gamma - z2 * vx
    B = -2.0 * (gamma * Gamma - z2 * cov_xy)
    C = Gamma * Gamma - z2 * vy
    disc = B * B - 4.0 * A * C

    if A > 0.0:
        if disc < 0.0:
            return ConfidenceSet.empty(level=level, method="fieller")
        s = math.sqrt(max(0.0, disc))
        r1 = (-B - s) / (2.0 * A)
        r2 = (-B + s) / (2.0 * A)
        lo, hi = (r1, r2) if r1 <= r2 else (r2, r1)
        return ConfidenceSet.bounded(lo, hi, level=level, method="fieller")

    if abs(A) <= 1e-15:
        if abs(B) <= 1e-15:
            return (
                ConfidenceSet.entire_real_line(level=level, method="fieller")
                if C <= 0.0
                else ConfidenceSet.empty(level=level, method="fieller")
            )
        root = -C / B
        if B > 0.0:
            return ConfidenceSet(
                kind=ConfidenceSetKind.UNBOUNDED_LEFT,
                intervals=((float("-inf"), root),),
                level=level,
                method="fieller",
                diagnostic_note="Denominator near critical weak-instrument threshold.",
            )
        return ConfidenceSet(
            kind=ConfidenceSetKind.UNBOUNDED_RIGHT,
            intervals=((root, float("inf")),),
            level=level,
            method="fieller",
            diagnostic_note="Denominator near critical weak-instrument threshold.",
        )

    # A < 0: denominator is not significantly different from zero -> entire real line or disconnected exterior
    if disc <= 0.0:
        return ConfidenceSet.entire_real_line(
            level=level,
            method="fieller",
            note="Exposure association not distinguishable from zero at nominal level; entire real line compatible.",
        )
    s = math.sqrt(disc)
    r1 = (-B - s) / (2.0 * A)
    r2 = (-B + s) / (2.0 * A)
    lo, hi = (r1, r2) if r1 <= r2 else (r2, r1)
    return ConfidenceSet(
        kind=ConfidenceSetKind.DISCONNECTED,
        intervals=((float("-inf"), lo), (hi, float("inf"))),
        level=level,
        method="fieller",
        diagnostic_note="Weak instrument: Fieller confidence set is disconnected (union of two rays).",
    )


def wald_ratio(
    gamma: float,
    se_gamma: float,
    Gamma: float,
    se_Gamma: float,
    estimand: EstimandContract,
    *,
    cov_xy: float = 0.0,
    se_mode: str = "delta",
    level: float = 0.95,
) -> MRResult:
    """Single-instrument Wald ratio with delta-method SE and exact Fieller confidence set (MR-401, MT-056)."""
    if se_gamma <= 0.0 or se_Gamma <= 0.0:
        raise ValueError("Standard errors must be strictly positive.")
    if not all(math.isfinite(x) for x in (gamma, se_gamma, Gamma, se_Gamma, cov_xy)):
        raise ValueError("Inputs to wald_ratio must be finite.")

    assumptions = AssumptionLedger.default_classical()

    if abs(gamma) <= 1e-15:
        assumptions.set("instrument_relevance", AssumptionState.CONTRADICTED, "Exposure association is zero.")
        return MRResult(
            method_id="wald_ratio",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "gamma_hat == 0"),
            standard_error=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "gamma_hat == 0"),
            p_value=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "gamma_hat == 0"),
            confidence_set=fieller_confidence_set(gamma, se_gamma, Gamma, se_Gamma, cov_xy=cov_xy, level=level),
            identification=IdentificationStatus.NOT_IDENTIFIED,
            assumptions=assumptions,
            instrument_strength={"F": 0.0, "denominator_unstable": True},
            claim_ceiling="NOT_IDENTIFIED",
        )

    f_stat = (gamma / se_gamma) ** 2
    theta = Gamma / gamma
    vx = se_gamma * se_gamma
    vy = se_Gamma * se_Gamma

    if se_mode == "first_order":
        var_theta = vy / (gamma * gamma)
    elif se_mode == "delta":
        var_theta = (vy / (gamma ** 2)) + ((Gamma ** 2) * vx / (gamma ** 4)) - (2.0 * Gamma * cov_xy / (gamma ** 3))
        if var_theta <= 0.0:
            var_theta = vy / (gamma * gamma)
    else:
        raise ValueError(f"Unknown se_mode: {se_mode!r}")

    se_theta = math.sqrt(var_theta)
    z_stat = theta / se_theta
    p_val = float(2.0 * stats.norm.sf(abs(z_stat)))
    cset = fieller_confidence_set(gamma, se_gamma, Gamma, se_Gamma, cov_xy=cov_xy, level=level)

    weak = f_stat < 10.0 or cset.kind != ConfidenceSetKind.BOUNDED
    if weak:
        assumptions.set("instrument_relevance", AssumptionState.DIAGNOSTIC_WARNING, f"Weak single instrument (F={f_stat:.2f})")
        ident = IdentificationStatus.WEAKLY_IDENTIFIED
        ceiling = "RESTRICTED_WEAK_IDENTIFICATION"
    else:
        assumptions.set("instrument_relevance", AssumptionState.EMPIRICALLY_SUPPORTED, f"Single instrument F={f_stat:.2f}")
        ident = IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        ceiling = "CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS"

    return MRResult(
        method_id="wald_ratio",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(theta),
        standard_error=Lifted.observed(se_theta),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=ident,
        assumptions=assumptions,
        instrument_strength={"F": f_stat, "denominator_unstable": weak, "se_mode": se_mode},
        claim_ceiling=ceiling,
    )
