"""MR-901 & MR-902: Legacy residual stratification benchmark and doubly-ranked nonlinear MR."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class StratumEstimate:
    stratum_index: int
    n: int
    mean_exposure: float
    instrument_f: float
    local_effect: float
    local_se: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "stratum_index": self.stratum_index,
            "n": self.n,
            "mean_exposure": self.mean_exposure,
            "instrument_f": self.instrument_f,
            "local_effect": self.local_effect,
            "local_se": self.local_se,
        }


@dataclass(frozen=True)
class NonlinearMRReport:
    method: str
    status_label: str
    strata: tuple[StratumEstimate, ...]
    heterogeneity_q: float
    heterogeneity_p: float
    rank_preservation_warning: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "status_label": self.status_label,
            "strata": [s.to_dict() for s in self.strata],
            "heterogeneity_q": self.heterogeneity_q,
            "heterogeneity_p": self.heterogeneity_p,
            "rank_preservation_warning": self.rank_preservation_warning,
        }


def _stratum_wald(g: np.ndarray, x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    g_c = g - np.mean(g)
    x_c = x - np.mean(x)
    y_c = y - np.mean(y)
    ss_g = float(np.sum(g_c * g_c))
    if ss_g <= 1e-12:
        return 0.0, float("nan"), float("nan")
    bx = float(np.sum(g_c * x_c) / ss_g)
    by = float(np.sum(g_c * y_c) / ss_g)
    rx = x_c - bx * g_c
    ry = y_c - by * g_c
    n = g.size
    dof = max(1, n - 2)
    se_x = math.sqrt(float(np.sum(rx * rx)) / (dof * ss_g))
    se_y = math.sqrt(float(np.sum(ry * ry)) / (dof * ss_g))
    f_stat = (bx / max(se_x, 1e-12)) ** 2
    if abs(bx) <= 1e-12:
        return f_stat, float("nan"), float("nan")
    return f_stat, by / bx, se_y / abs(bx)


def doubly_ranked_nonlinear_mr(
    instrument: np.ndarray,
    exposure: np.ndarray,
    outcome: np.ndarray,
    *,
    n_strata: int = 5,
) -> NonlinearMRReport:
    """MR-902: Individual-level doubly-ranked stratification (Tian et al.).

    Requires individual-level arrays (ENT321) and warns that rank-preservation failure
    under effect modification can still induce bias (ENT322).
    """
    g = np.asarray(instrument, dtype=np.float64)
    x = np.asarray(exposure, dtype=np.float64)
    y = np.asarray(outcome, dtype=np.float64)
    if g.ndim != 1 or x.shape != g.shape or y.shape != g.shape:
        raise ValueError("Doubly-ranked nonlinear MR requires 1D individual-level arrays (ENT321).")
    n = g.size
    if n < n_strata * 10:
        raise ValueError(f"Insufficient individual-level sample size ({n}) for {n_strata} strata.")

    # Step 1: sort by instrument into pre-strata of size n_strata
    order_g = np.argsort(g, kind="mergesort")
    n_pre = n // n_strata
    strata_indices: list[list[int]] = [[] for _ in range(n_strata)]
    for block in range(n_pre):
        chunk = order_g[block * n_strata : (block + 1) * n_strata]
        # Step 2: within each pre-stratum, rank by exposure
        sub_order = chunk[np.argsort(x[chunk], kind="mergesort")]
        for s_idx in range(n_strata):
            strata_indices[s_idx].append(int(sub_order[s_idx]))

    estimates: list[StratumEstimate] = []
    for s_idx, idxs in enumerate(strata_indices):
        idx_arr = np.asarray(idxs, dtype=int)
        f_stat, eff, se = _stratum_wald(g[idx_arr], x[idx_arr], y[idx_arr])
        estimates.append(
            StratumEstimate(
                stratum_index=s_idx,
                n=int(idx_arr.size),
                mean_exposure=float(np.mean(x[idx_arr])),
                instrument_f=f_stat,
                local_effect=eff,
                local_se=se,
            )
        )

    valid = [e for e in estimates if math.isfinite(e.local_effect) and math.isfinite(e.local_se) and e.local_se > 0]
    if len(valid) >= 2:
        w = np.array([1.0 / (e.local_se ** 2) for e in valid])
        th = np.array([e.local_effect for e in valid])
        mean_th = float(np.sum(w * th) / np.sum(w))
        q_stat = float(np.sum(w * ((th - mean_th) ** 2)))
        q_p = float(stats.chi2.sf(q_stat, df=len(valid) - 1))
    else:
        q_stat, q_p = 0.0, 1.0

    return NonlinearMRReport(
        method="doubly_ranked_nonlinear_mr",
        status_label="RANK_PRESERVATION_UNRESOLVED",
        strata=tuple(estimates),
        heterogeneity_q=q_stat,
        heterogeneity_p=q_p,
        rank_preservation_warning=(
            "Doubly-ranked stratification is NOT universally unbiased; genetic effect modification "
            "violating rank preservation can still induce stratification bias (ENT322)."
        ),
    )


def residual_nonlinear_mr_benchmark(
    instrument: np.ndarray,
    exposure: np.ndarray,
    outcome: np.ndarray,
    *,
    n_strata: int = 5,
) -> NonlinearMRReport:
    """MR-901: Legacy residual-based nonlinear MR benchmark explicitly labeled LEGACY_ASSUMPTION_SENSITIVE."""
    g = np.asarray(instrument, dtype=np.float64)
    x = np.asarray(exposure, dtype=np.float64)
    y = np.asarray(outcome, dtype=np.float64)
    if g.ndim != 1 or x.shape != g.shape or y.shape != g.shape:
        raise ValueError("Residual nonlinear MR requires 1D individual-level arrays (ENT321).")
    slope = float(np.cov(g, x)[0, 1] / max(np.var(g), 1e-12))
    x_free = x - slope * (g - np.mean(g))
    edges = np.quantile(x_free, np.linspace(0.0, 1.0, n_strata + 1))
    estimates: list[StratumEstimate] = []
    for s_idx in range(n_strata):
        lo, hi = edges[s_idx], edges[s_idx + 1]
        mask = (x_free >= lo) & (x_free <= hi if s_idx == n_strata - 1 else x_free < hi)
        if np.sum(mask) < 5:
            continue
        f_stat, eff, se = _stratum_wald(g[mask], x[mask], y[mask])
        estimates.append(
            StratumEstimate(
                stratum_index=s_idx,
                n=int(np.sum(mask)),
                mean_exposure=float(np.mean(x[mask])),
                instrument_f=f_stat,
                local_effect=eff,
                local_se=se,
            )
        )
    return NonlinearMRReport(
        method="residual_stratification_benchmark",
        status_label="LEGACY_ASSUMPTION_SENSITIVE",
        strata=tuple(estimates),
        heterogeneity_q=0.0,
        heterogeneity_p=1.0,
        rank_preservation_warning="Residual stratification is biased under non-constant genetic effects; benchmark only.",
    )
