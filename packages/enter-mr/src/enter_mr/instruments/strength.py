"""MR-203: Instrument strength engine for univariable and conditional MVMR designs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class InstrumentStrengthReport:
    n_instruments: int
    individual_f: tuple[float, ...]
    mean_f: float
    median_f: float
    min_f: float
    max_f: float
    conventional_f10_diagnostic: str
    explained_variance_r2: float | None = None
    locus_mean_f: dict[str, float] | None = None
    conditional_f_per_exposure: dict[str, float] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_instruments": self.n_instruments,
            "mean_f": self.mean_f,
            "median_f": self.median_f,
            "min_f": self.min_f,
            "max_f": self.max_f,
            "conventional_f10_diagnostic": self.conventional_f10_diagnostic,
            "explained_variance_r2": self.explained_variance_r2,
            "locus_mean_f": self.locus_mean_f,
            "conditional_f_per_exposure": self.conditional_f_per_exposure,
        }


def compute_instrument_strength(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    *,
    sample_size: int | None = None,
    locus_ids: tuple[str, ...] | None = None,
) -> InstrumentStrengthReport:
    """Compute F_j = gamma_hat_j^2 / SE(gamma_hat_j)^2 and distribution diagnostics (MR-203)."""
    g = np.asarray(gamma, dtype=np.float64)
    se = np.asarray(se_gamma, dtype=np.float64)
    if g.ndim != 1 or se.shape != g.shape:
        raise ValueError("gamma and se_gamma must be 1D arrays of equal length.")
    if g.size == 0:
        raise ValueError("Cannot compute instrument strength on zero instruments.")
    if np.any(se <= 0.0) or not np.all(np.isfinite(g)) or not np.all(np.isfinite(se)):
        raise ValueError("gamma and se_gamma must be finite with strictly positive standard errors.")

    f_vals = (g / se) ** 2
    mean_f = float(np.mean(f_vals))
    median_f = float(np.median(f_vals))
    min_f = float(np.min(f_vals))
    max_f = float(np.max(f_vals))

    diag = (
        "mean_F_above_10_conventional_diagnostic_only"
        if mean_f > 10.0
        else "weak_instrument_warning_mean_F_le_10"
    )

    r2: float | None = None
    if sample_size is not None and sample_size > 2:
        r2 = float(np.sum(f_vals / (f_vals + sample_size - 2.0)))

    locus_map: dict[str, float] | None = None
    if locus_ids is not None and len(locus_ids) == g.size:
        buckets: dict[str, list[float]] = {}
        for lid, fv in zip(locus_ids, f_vals):
            buckets.setdefault(lid, []).append(float(fv))
        locus_map = {lid: float(np.mean(vs)) for lid, vs in buckets.items()}

    return InstrumentStrengthReport(
        n_instruments=int(g.size),
        individual_f=tuple(float(v) for v in f_vals),
        mean_f=mean_f,
        median_f=median_f,
        min_f=min_f,
        max_f=max_f,
        conventional_f10_diagnostic=diag,
        explained_variance_r2=r2,
        locus_mean_f=locus_map,
    )


def compute_conditional_mvmr_f(
    G: np.ndarray,
    se_G: np.ndarray,
    exposure_names: tuple[str, ...] | None = None,
) -> dict[str, float]:
    """Sanderson-Windmeijer style conditional F-statistic for each exposure in MVMR (MR-203, ENT312)."""
    G_mat = np.asarray(G, dtype=np.float64)
    se_mat = np.asarray(se_G, dtype=np.float64)
    if G_mat.ndim != 2 or se_mat.shape != G_mat.shape:
        raise ValueError("G and se_G must be 2D arrays of identical shape (p, K).")
    p, k = G_mat.shape
    names = exposure_names if exposure_names is not None else tuple(f"exposure_{i}" for i in range(k))
    if len(names) != k:
        raise ValueError("exposure_names length must match number of columns in G.")

    if k == 1:
        return {names[0]: float(np.mean((G_mat[:, 0] / se_mat[:, 0]) ** 2))}

    dof = p - (k - 1)
    if dof <= 0:
        return {name: 0.0 for name in names}

    cond_f: dict[str, float] = {}
    for j in range(k):
        y = G_mat[:, j]
        X_other = np.delete(G_mat, j, axis=1)
        w = 1.0 / (se_mat[:, j] ** 2)
        sw = np.sqrt(w)
        # Weighted least squares projection of exposure j on all other exposures
        Xw = X_other * sw[:, None]
        yw = y * sw
        coef, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
        resid = y - X_other @ coef
        # Variance of residual incorporating estimation error of other exposures
        var_resid = (se_mat[:, j] ** 2) + np.sum((se_mat[:, [m for m in range(k) if m != j]] * coef[None, :]) ** 2, axis=1)
        q_stat = float(np.sum((resid ** 2) / np.maximum(var_resid, 1e-18)))
        cond_f[names[j]] = q_stat / float(dof)
    return cond_f
