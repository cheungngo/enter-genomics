"""MR-404: Weak-instrument-robust Anderson-Rubin test and confidence-set inversion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import stats

from enter_mr.contracts.identification import ConfidenceSet, ConfidenceSetKind
from enter_mr.numerical.linalg import audited_spd_solve


@dataclass(frozen=True)
class AndersonRubinResult:
    null_value: float
    test_statistic: float
    p_value: float
    reference_distribution: str
    effective_rank: int
    confidence_set: ConfidenceSet
    identification_strength: str
    calibration_scope: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "null_value": self.null_value,
            "test_statistic": self.test_statistic,
            "p_value": self.p_value,
            "reference_distribution": self.reference_distribution,
            "effective_rank": self.effective_rank,
            "confidence_set": self.confidence_set.to_dict(),
            "identification_strength": self.identification_strength,
            "calibration_scope": self.calibration_scope,
        }


def _ar_stat(
    theta0: float,
    g: np.ndarray,
    G: np.ndarray,
    sigma_x: np.ndarray,
    sigma_y: np.ndarray,
    sigma_xy: np.ndarray,
) -> tuple[float, int]:
    r = G - theta0 * g
    V = sigma_y + (theta0 * theta0) * sigma_x - theta0 * (sigma_xy + sigma_xy.T)
    sol, audit = audited_spd_solve(V, r)
    return float(r @ sol), audit.numerical_rank


def anderson_rubin_test(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    *,
    null_value: float = 0.0,
    sigma_x: np.ndarray | None = None,
    sigma_y: np.ndarray | None = None,
    sigma_xy: np.ndarray | None = None,
    level: float = 0.95,
    grid_points: int = 801,
) -> AndersonRubinResult:
    """Anderson-Rubin test T(theta_0) and set inversion preserving bounded/unbounded/empty/disconnected topologies (MR-404)."""
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    p = g.size
    if p == 0:
        raise ValueError("Anderson-Rubin test requires at least 1 instrument.")

    sx = np.diag(se_g ** 2) if sigma_x is None else np.asarray(sigma_x, dtype=np.float64)
    sy = np.diag(se_G ** 2) if sigma_y is None else np.asarray(sigma_y, dtype=np.float64)
    sxy = np.zeros((p, p), dtype=np.float64) if sigma_xy is None else np.asarray(sigma_xy, dtype=np.float64)

    t0, eff_rank = _ar_stat(null_value, g, G, sx, sy, sxy)
    p_val = float(stats.chi2.sf(t0, df=eff_rank))
    crit = float(stats.chi2.ppf(level, df=eff_rank))

    # Check behavior as |theta| -> inf: lim T(theta) = g^T Sigma_X^-1 g
    sol_inf, _ = audited_spd_solve(sx, g)
    t_inf = float(g @ sol_inf)
    inf_included = t_inf <= crit

    # Build adaptive grid around IVW-like center
    denom = float(np.sum((g ** 2) / np.maximum(np.diag(sy), 1e-18)))
    center = float(np.sum((g * G) / np.maximum(np.diag(sy), 1e-18)) / denom) if denom > 1e-12 else 0.0
    span = max(5.0, 5.0 * abs(center) + 5.0)
    grid = np.linspace(center - span, center + span, grid_points)
    vals = np.array([_ar_stat(float(th), g, G, sx, sy, sxy)[0] for th in grid], dtype=np.float64)
    inside = vals <= crit

    if not np.any(inside) and not inf_included:
        cset = ConfidenceSet.empty(
            level=level,
            method="anderson_rubin",
            note="Empty AR set indicates heterogeneity or invalid instruments (AR is not robust to pleiotropy).",
        )
        strength_label = "misspecified_or_heterogeneous"
    elif np.all(inside) and inf_included:
        cset = ConfidenceSet.entire_real_line(
            level=level,
            method="anderson_rubin",
            note="All theta values accepted at nominal level (very weak instruments).",
        )
        strength_label = "unidentified_weak_instruments"
    else:
        # Extract contiguous accepted segments on grid
        segments: list[tuple[float, float]] = []
        in_seg = False
        start_val = 0.0
        for i, flag in enumerate(inside):
            if flag and not in_seg:
                start_val = float(grid[i])
                in_seg = True
            elif not flag and in_seg:
                segments.append((start_val, float(grid[i - 1])))
                in_seg = False
        if in_seg:
            segments.append((start_val, float(grid[-1])))

        if inf_included:
            if len(segments) >= 2:
                cset = ConfidenceSet(
                    kind=ConfidenceSetKind.DISCONNECTED,
                    intervals=((float("-inf"), segments[0][1]), (segments[-1][0], float("inf"))),
                    level=level,
                    method="anderson_rubin",
                    diagnostic_note="Weak instruments: AR confidence set is disconnected and unbounded.",
                )
            else:
                cset = ConfidenceSet.entire_real_line(level=level, method="anderson_rubin")
            strength_label = "weakly_identified"
        elif len(segments) == 1:
            cset = ConfidenceSet.bounded(segments[0][0], segments[0][1], level=level, method="anderson_rubin")
            strength_label = "bounded_under_valid_iv"
        else:
            cset = ConfidenceSet(
                kind=ConfidenceSetKind.DISCONNECTED,
                intervals=tuple(segments),
                level=level,
                method="anderson_rubin",
                diagnostic_note="Disconnected AR confidence set.",
            )
            strength_label = "weakly_identified"

    return AndersonRubinResult(
        null_value=null_value,
        test_statistic=t0,
        p_value=p_val,
        reference_distribution=f"chi2(df={eff_rank})",
        effective_rank=eff_rank,
        confidence_set=cset,
        identification_strength=strength_label,
        calibration_scope="valid_iv_known_covariance_not_pleiotropy_robust",
    )
