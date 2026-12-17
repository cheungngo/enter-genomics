"""MR-402: Fixed-effect, multiplicative random-effects, and generalized correlated IVW."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats

from enter_mr.contracts.assumptions import AssumptionLedger, AssumptionState
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import ConfidenceSet, IdentificationStatus
from enter_mr.contracts.missingness import Lifted, MissingReason
from enter_mr.contracts.results import ImplementationKind, MRResult
from enter_mr.instruments.strength import compute_instrument_strength
from enter_mr.numerical.linalg import audited_spd_solve


def ivw_estimate(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    mode: str = "random_effects",
    signed_ld: np.ndarray | None = None,
    locus_ids: tuple[str, ...] | None = None,
    level: float = 0.95,
) -> MRResult:
    """IVW and generalized correlated-instrument IVW via audited linear solves (MR-402)."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)

    assumptions = AssumptionLedger.default_classical()

    if g.size == 0:
        return MRResult(
            method_id="generalized_ivw" if signed_ld is not None else "ivw",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Zero instruments"),
            standard_error=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Zero instruments"),
            p_value=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Zero instruments"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="ivw"),
            identification=IdentificationStatus.INSUFFICIENT_INFORMATION,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    strength = compute_instrument_strength(g, se_g, locus_ids=locus_ids)
    p = g.size

    if signed_ld is not None:
        R = np.asarray(signed_ld, dtype=np.float64)
        sigma_y = np.outer(se_G, se_G) * R
        try:
            W_g, audit = audited_spd_solve(sigma_y, g)
            W_G, _ = audited_spd_solve(sigma_y, G)
        except ValueError as exc:
            assumptions.set("ld_specification", AssumptionState.CONTRADICTED, str(exc))
            return MRResult(
                method_id="generalized_ivw",
                implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
                estimand=estimand,
                effect=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, str(exc)),
                standard_error=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, str(exc)),
                p_value=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, str(exc)),
                confidence_set=ConfidenceSet.unavailable(level=level, method="generalized_ivw", note=str(exc)),
                identification=IdentificationStatus.NOT_IDENTIFIED,
                assumptions=assumptions,
                instrument_strength=strength.to_dict(),
                claim_ceiling="NOT_IDENTIFIED",
            )
        denom = float(g @ W_g)
        if denom <= 1e-18:
            return MRResult(
                method_id="generalized_ivw",
                implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
                estimand=estimand,
                effect=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "g^T W g <= 0"),
                standard_error=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "g^T W g <= 0"),
                p_value=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "g^T W g <= 0"),
                confidence_set=ConfidenceSet.unavailable(level=level, method="generalized_ivw"),
                identification=IdentificationStatus.NOT_IDENTIFIED,
                assumptions=assumptions,
                instrument_strength=strength.to_dict(),
                claim_ceiling="NOT_IDENTIFIED",
            )
        theta = float((g @ W_G) / denom)
        resid = G - theta * g
        W_resid, _ = audited_spd_solve(sigma_y, resid)
        q_stat = float(resid @ W_resid)
        dof = max(1, p - 1)
        phi = max(1.0, q_stat / dof) if (mode == "random_effects" and p > 1) else 1.0
        se_theta = math.sqrt(phi / denom)
        rank = audit.numerical_rank
        method_id = "generalized_ivw"
        assumptions.set("ld_specification", AssumptionState.EMPIRICALLY_SUPPORTED, "Audited signed LD covariance solve")
        weights = np.abs(g * W_g)
    else:
        w = 1.0 / (se_G ** 2)
        denom = float(np.sum(w * (g ** 2)))
        if denom <= 1e-18:
            return MRResult(
                method_id="ivw",
                implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
                estimand=estimand,
                effect=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Sum w g^2 == 0"),
                standard_error=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Sum w g^2 == 0"),
                p_value=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Sum w g^2 == 0"),
                confidence_set=ConfidenceSet.unavailable(level=level, method="ivw"),
                identification=IdentificationStatus.NOT_IDENTIFIED,
                assumptions=assumptions,
                instrument_strength=strength.to_dict(),
                claim_ceiling="NOT_IDENTIFIED",
            )
        theta = float(np.sum(w * g * G) / denom)
        q_stat = float(np.sum(w * ((G - theta * g) ** 2)))
        dof = max(1, p - 1)
        phi = max(1.0, q_stat / dof) if (mode == "random_effects" and p > 1) else 1.0
        se_theta = math.sqrt(phi / denom)
        rank = p
        method_id = "ivw"
        weights = w * (g ** 2)

    q_p = float(stats.chi2.sf(q_stat, df=p - 1)) if p > 1 else 1.0
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    p_val = float(2.0 * stats.norm.sf(abs(theta / se_theta)))
    cset = ConfidenceSet.bounded(theta - z_crit * se_theta, theta + z_crit * se_theta, level=level, method=method_id)

    # Weight concentration and leave-one-out range (for independent mode)
    total_w = float(np.sum(weights))
    max_weight = float(np.max(weights) / total_w) if total_w > 0 else 0.0
    max_locus_weight = max_weight
    if locus_ids is not None and len(locus_ids) == p and total_w > 0:
        loc_w: dict[str, float] = {}
        for lid, wi in zip(locus_ids, weights):
            loc_w[lid] = loc_w.get(lid, 0.0) + float(wi)
        max_locus_weight = max(loc_w.values()) / total_w

    loo_vals: list[float] = []
    if signed_ld is None and p > 2:
        w_vec = 1.0 / (se_G ** 2)
        for i in range(p):
            mask = np.arange(p) != i
            d_i = float(np.sum(w_vec[mask] * (g[mask] ** 2)))
            if d_i > 1e-18:
                loo_vals.append(float(np.sum(w_vec[mask] * g[mask] * G[mask]) / d_i))

    if strength.mean_f < 10.0:
        assumptions.set("instrument_relevance", AssumptionState.DIAGNOSTIC_WARNING, f"Mean F={strength.mean_f:.2f} < 10")
        ident = IdentificationStatus.WEAKLY_IDENTIFIED
        ceiling = "RESTRICTED_WEAK_IDENTIFICATION"
    else:
        assumptions.set("instrument_relevance", AssumptionState.EMPIRICALLY_SUPPORTED, f"Mean F={strength.mean_f:.2f}")
        ident = IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        ceiling = "CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS"

    het: dict[str, Any] = {
        "weighting_method": mode,
        "instrument_rank": rank,
        "effective_degrees_of_freedom": p - 1 if p > 1 else 0,
        "heterogeneity_Q": q_stat,
        "heterogeneity_p": q_p,
        "dispersion": phi,
        "maximum_weight": max_weight,
        "maximum_locus_weight": max_locus_weight,
        "leave_one_out_range": [min(loo_vals), max(loo_vals)] if loo_vals else None,
        "first_order_disclosure": "First-order IVW treats estimated exposure associations as fixed in basic variance.",
    }

    return MRResult(
        method_id=method_id,
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(theta),
        standard_error=Lifted.observed(se_theta),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=ident,
        assumptions=assumptions,
        instrument_strength=strength.to_dict(),
        heterogeneity=het,
        claim_ceiling=ceiling,
    )
