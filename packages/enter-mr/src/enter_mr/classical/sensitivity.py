"""MR-403: Classical sensitivity estimators (MR-Egger, weighted/simple median, weighted mode, LOO, radial)."""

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


def _i2_gx(gamma_pos: np.ndarray, se_gamma: np.ndarray) -> float:
    """Bowden et al. I^2_GX regression-dilution diagnostic for MR-Egger."""
    if gamma_pos.size < 2:
        return 0.0
    w = 1.0 / (se_gamma ** 2)
    g_bar = float(np.sum(w * gamma_pos) / np.sum(w))
    q_gx = float(np.sum(w * ((gamma_pos - g_bar) ** 2)))
    df = gamma_pos.size - 1
    if q_gx <= df or q_gx <= 0.0:
        return 0.0
    return float((q_gx - df) / q_gx)


def egger_regression(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    level: float = 0.95,
) -> MRResult:
    """MR-Egger with positive exposure orientation policy and I^2_GX diagnostic (MR-403)."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()

    if g.size < 3:
        return MRResult(
            method_id="egger",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "MR-Egger requires >= 3 instruments"),
            standard_error=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "MR-Egger requires >= 3 instruments"),
            p_value=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "MR-Egger requires >= 3 instruments"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="egger"),
            identification=IdentificationStatus.INSUFFICIENT_INFORMATION,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    # Orient all instruments so gamma >= 0
    sign = np.where(g < 0.0, -1.0, 1.0)
    g_pos = g * sign
    G_pos = G * sign
    w = 1.0 / (se_G ** 2)
    X = np.column_stack([np.ones_like(g_pos), g_pos])
    sw = np.sqrt(w)
    Xw = X * sw[:, None]
    yw = G_pos * sw

    coef, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    intercept, slope = float(coef[0]), float(coef[1])
    resid = G_pos - X @ coef
    q_prime = float(np.sum(w * (resid ** 2)))
    df = g.size - 2
    phi = max(1.0, q_prime / df)
    xtx = Xw.T @ Xw
    if np.linalg.cond(xtx) > 1e12:
        return MRResult(
            method_id="egger",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, "Collinear Egger design"),
            standard_error=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, "Collinear Egger design"),
            p_value=Lifted.missing(MissingReason.INSUFFICIENT_INSTRUMENT_RANK, "Collinear Egger design"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="egger"),
            identification=IdentificationStatus.NOT_IDENTIFIED,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )
    cov = phi * np.linalg.inv(xtx)
    se_int = math.sqrt(float(cov[0, 0]))
    se_slope = math.sqrt(float(cov[1, 1]))
    p_slope = float(2.0 * stats.t.sf(abs(slope / se_slope), df=df))
    p_int = float(2.0 * stats.t.sf(abs(intercept / se_int), df=df))
    t_crit = float(stats.t.ppf(0.5 + 0.5 * level, df=df))
    cset = ConfidenceSet.bounded(slope - t_crit * se_slope, slope + t_crit * se_slope, level=level, method="egger")

    i2_gx = _i2_gx(g_pos, se_g)
    strength = compute_instrument_strength(g, se_g)
    # ENT303: nonsignificant intercept NEVER marks exclusion_restriction or InSIDE proven
    if p_int < 0.05:
        assumptions.set("exclusion_restriction", AssumptionState.DIAGNOSTIC_WARNING, f"Egger intercept p={p_int:.4g}")
    ident = IdentificationStatus.WEAKLY_IDENTIFIED if i2_gx < 0.6 else IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
    ceiling = "RESTRICTED_WEAK_IDENTIFICATION" if i2_gx < 0.6 else "CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS"

    return MRResult(
        method_id="egger",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(slope),
        standard_error=Lifted.observed(se_slope),
        p_value=Lifted.observed(p_slope),
        confidence_set=cset,
        identification=ident,
        assumptions=assumptions,
        instrument_strength={**strength.to_dict(), "I2_GX": i2_gx},
        heterogeneity={"Q_prime": q_prime, "df": df, "dispersion": phi},
        diagnostics={
            "intercept": intercept,
            "intercept_se": se_int,
            "intercept_p": p_int,
            "orientation_policy": "all_gamma_positive",
        },
        claim_ceiling=ceiling,
    )


def _weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float = 0.5) -> float:
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    w = w / np.sum(w)
    cum = np.cumsum(w) - 0.5 * w
    return float(np.interp(q, cum, v))


def weighted_median(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    simple: bool = False,
    n_boot: int = 500,
    seed: int = 2026,
    level: float = 0.95,
) -> MRResult:
    """Weighted (or simple) median MR estimator with parametric bootstrap SE (MR-403)."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()
    method_id = "simple_median" if simple else "weighted_median"

    if g.size < 3 or np.any(np.abs(g) <= 1e-15):
        return MRResult(
            method_id=method_id,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            standard_error=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            p_value=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            confidence_set=ConfidenceSet.unavailable(level=level, method=method_id),
            identification=IdentificationStatus.INSUFFICIENT_INFORMATION,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    ratios = G / g
    w = np.ones_like(g) if simple else (g ** 2) / (se_G ** 2)
    est = _weighted_quantile(ratios, w, 0.5)

    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        gb = rng.normal(g, se_g)
        Gb = rng.normal(G, se_G)
        safe_gb = np.where(np.abs(gb) < 1e-12, np.sign(g) * 1e-12, gb)
        rb = Gb / safe_gb
        wb = np.ones_like(g) if simple else (safe_gb ** 2) / (se_G ** 2)
        boots[b] = _weighted_quantile(rb, wb, 0.5)

    se_est = float(np.std(boots, ddof=1))
    p_val = float(2.0 * stats.norm.sf(abs(est / se_est))) if se_est > 0 else 1.0
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    cset = ConfidenceSet.bounded(est - z_crit * se_est, est + z_crit * se_est, level=level, method=method_id)
    strength = compute_instrument_strength(g, se_g)
    ident = IdentificationStatus.WEAKLY_IDENTIFIED if strength.mean_f < 10.0 else IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS

    return MRResult(
        method_id=method_id,
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(est),
        standard_error=Lifted.observed(se_est),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=ident,
        assumptions=assumptions,
        instrument_strength=strength.to_dict(),
        diagnostics={"n_boot": n_boot, "seed": seed},
        claim_ceiling="CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS"
        if ident == IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        else "RESTRICTED_WEAK_IDENTIFICATION",
    )


def _kde_mode(ratios: np.ndarray, weights: np.ndarray, phi: float = 1.0) -> float:
    w = weights / np.sum(weights)
    sd = float(np.std(ratios, ddof=1)) if ratios.size > 1 else 1.0
    iqr = float(np.subtract(*np.percentile(ratios, [75, 25]))) / 1.349
    scale = min(sd, iqr) if iqr > 0 else sd
    bw = max(1e-6, 0.9 * phi * max(scale, 1e-6) * (ratios.size ** (-0.2)))
    grid = np.linspace(float(np.min(ratios)), float(np.max(ratios)), 512)
    diffs = (grid[:, None] - ratios[None, :]) / bw
    dens = np.sum(w[None, :] * np.exp(-0.5 * diffs * diffs), axis=1)
    return float(grid[int(np.argmax(dens))])


def weighted_mode(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    estimand: EstimandContract,
    *,
    phi: float = 1.0,
    n_boot: int = 400,
    seed: int = 2026,
    level: float = 0.95,
) -> MRResult:
    """Weighted mode-based estimator (Hartwig et al. MBE) with bootstrap SE (MR-403)."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()

    if g.size < 3 or np.any(np.abs(g) <= 1e-15):
        return MRResult(
            method_id="weighted_mode",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            standard_error=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            p_value=Lifted.missing(MissingReason.NO_ELIGIBLE_INSTRUMENTS, "Requires >=3 nonzero instruments"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="weighted_mode"),
            identification=IdentificationStatus.INSUFFICIENT_INFORMATION,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    ratios = G / g
    se_ratio = np.sqrt((se_G ** 2) / (g ** 2) + ((G ** 2) * (se_g ** 2)) / (g ** 4))
    w = 1.0 / np.maximum(se_ratio ** 2, 1e-18)
    est = _kde_mode(ratios, w, phi=phi)

    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        rb = rng.normal(ratios, se_ratio)
        boots[b] = _kde_mode(rb, w, phi=phi)

    se_est = float(np.std(boots, ddof=1))
    p_val = float(2.0 * stats.norm.sf(abs(est / se_est))) if se_est > 0 else 1.0
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    cset = ConfidenceSet.bounded(est - z_crit * se_est, est + z_crit * se_est, level=level, method="weighted_mode")
    strength = compute_instrument_strength(g, se_g)
    ident = IdentificationStatus.WEAKLY_IDENTIFIED if strength.mean_f < 10.0 else IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS

    return MRResult(
        method_id="weighted_mode",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(est),
        standard_error=Lifted.observed(se_est),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=ident,
        assumptions=assumptions,
        instrument_strength=strength.to_dict(),
        diagnostics={"phi": phi, "n_boot": n_boot, "seed": seed},
        claim_ceiling="CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS"
        if ident == IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        else "RESTRICTED_WEAK_IDENTIFICATION",
    )


def heterogeneity_test(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    theta: float,
) -> dict[str, float]:
    w = 1.0 / (np.asarray(se_Gamma, dtype=np.float64) ** 2)
    q_stat = float(np.sum(w * ((np.asarray(Gamma, dtype=np.float64) - theta * np.asarray(gamma, dtype=np.float64)) ** 2)))
    df = max(1, len(gamma) - 1)
    p_val = float(stats.chi2.sf(q_stat, df=df)) if len(gamma) > 1 else 1.0
    return {"Q": q_stat, "df": float(df), "p_value": p_val}


def leave_one_out(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    rsids: tuple[str, ...],
) -> list[dict[str, Any]]:
    g = np.asarray(gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    w = 1.0 / (np.asarray(se_Gamma, dtype=np.float64) ** 2)
    out: list[dict[str, Any]] = []
    for i, rsid in enumerate(rsids):
        mask = np.arange(g.size) != i
        denom = float(np.sum(w[mask] * (g[mask] ** 2)))
        est = float(np.sum(w[mask] * g[mask] * G[mask]) / denom) if denom > 1e-18 else float("nan")
        out.append({"omitted_variant": rsid, "ivw_estimate": est})
    return out


def leave_one_locus_out(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    locus_ids: tuple[str, ...],
) -> list[dict[str, Any]]:
    g = np.asarray(gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    w = 1.0 / (np.asarray(se_Gamma, dtype=np.float64) ** 2)
    unique_loci = sorted(set(locus_ids))
    out: list[dict[str, Any]] = []
    for lid in unique_loci:
        mask = np.array([x != lid for x in locus_ids], dtype=bool)
        if not np.any(mask):
            continue
        denom = float(np.sum(w[mask] * (g[mask] ** 2)))
        est = float(np.sum(w[mask] * g[mask] * G[mask]) / denom) if denom > 1e-18 else float("nan")
        out.append({"omitted_locus": lid, "ivw_estimate": est})
    return out


def radial_diagnostics(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    rsids: tuple[str, ...],
    theta: float,
) -> list[dict[str, Any]]:
    g = np.asarray(gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    w = (g ** 2) / (se_G ** 2)
    qj = w * ((G / np.where(np.abs(g) > 1e-15, g, 1e-15) - theta) ** 2)
    return [
        {
            "rsid": rsid,
            "sqrt_weight": float(math.sqrt(wi)),
            "q_contribution": float(qi),
            "p_outlier": float(stats.chi2.sf(qi, df=1)),
        }
        for rsid, wi, qi in zip(rsids, w, qj)
    ]
