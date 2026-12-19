"""Donor-aware cluster-robust inference: CR0, CR1, CR1S, and genuine Bell-McCaffrey CR2 (Section 8.2 & 8.6)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import linalg, stats


class ClusterVarianceKind(str, Enum):
    CR0 = "CR0"
    CR1 = "CR1"
    CR1S = "CR1S"
    CR2 = "CR2"


@dataclass(frozen=True)
class ClusteredOLSResult:
    beta: tuple[float, ...]
    se: tuple[float, ...]
    t_stat: tuple[float, ...]
    p_value: tuple[float, ...]
    vcov: tuple[tuple[float, ...], ...]
    variance_kind: ClusterVarianceKind
    n_observations: int
    n_independent_donors: int
    df: float
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "beta": list(self.beta),
            "se": list(self.se),
            "t_stat": list(self.t_stat),
            "p_value": list(self.p_value),
            "variance_kind": self.variance_kind.value,
            "n_observations": self.n_observations,
            "n_independent_donors": self.n_independent_donors,
            "df": self.df,
            "bar_increment": self.bar_increment,
        }


def _inv_sqrt_psd(mat: np.ndarray, eps: float = 1e-10) -> np.ndarray:
    """Symmetric inverse square root (I - H_gg)^{-1/2} via eigendecomposition."""
    vals, vecs = linalg.eigh(mat)
    vals_clipped = np.clip(vals, eps, None)
    return (vecs * (1.0 / np.sqrt(vals_clipped))) @ vecs.T


def donor_clustered_ols(
    X: np.ndarray,
    y: np.ndarray,
    donor_ids: Sequence[Any],
    *,
    variance_kind: ClusterVarianceKind = ClusterVarianceKind.CR2,
) -> ClusteredOLSResult:
    """Fit OLS with explicit CR0, CR1, CR1S, or genuine Bell-McCaffrey CR2 (never mislabeling CR1S as CR2)."""
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    if X_arr.ndim != 2 or y_arr.ndim != 1 or X_arr.shape[0] != y_arr.size:
        raise ValueError("X must be 2D and y must be 1D with matching row counts.")
    n, k = X_arr.shape
    if len(donor_ids) != n:
        raise ValueError("donor_ids length must match number of observations.")

    unique_donors = list(dict.fromkeys(donor_ids))
    G = len(unique_donors)
    if G < 2 or n <= k:
        raise ValueError(f"Need at least 2 independent donors and n > k (got G={G}, n={n}, k={k}).")

    XtX_inv = linalg.pinv(X_arr.T @ X_arr)
    beta = XtX_inv @ (X_arr.T @ y_arr)
    resid = y_arr - X_arr @ beta

    donor_arr = np.asarray(donor_ids)
    meat = np.zeros((k, k), dtype=float)

    for d in unique_donors:
        idx = np.where(donor_arr == d)[0]
        Xg = X_arr[idx, :]
        eg = resid[idx]
        if variance_kind == ClusterVarianceKind.CR2:
            # Genuine Bell-McCaffrey CR2 adjustment: A_g = (I - H_gg)^{-1/2}
            H_gg = Xg @ XtX_inv @ Xg.T
            I_minus_H = np.eye(idx.size) - H_gg
            A_g = _inv_sqrt_psd(I_minus_H)
            eg_adj = A_g @ eg
        else:
            eg_adj = eg
        score_g = Xg.T @ eg_adj
        meat += np.outer(score_g, score_g)

    vcov = XtX_inv @ meat @ XtX_inv
    if variance_kind == ClusterVarianceKind.CR1:
        vcov *= G / (G - 1.0)
    elif variance_kind == ClusterVarianceKind.CR1S:
        vcov *= (G / (G - 1.0)) * ((n - 1.0) / (n - k))

    se = np.sqrt(np.clip(np.diag(vcov), 0.0, None))
    t_stat = np.where(se > 0.0, beta / se, 0.0)
    df = float(max(1, G - 1))
    p_val = 2.0 * stats.t.sf(np.abs(t_stat), df=df)

    return ClusteredOLSResult(
        beta=tuple(float(v) for v in beta),
        se=tuple(float(v) for v in se),
        t_stat=tuple(float(v) for v in t_stat),
        p_value=tuple(float(v) for v in p_val),
        vcov=tuple(tuple(float(c) for c in row) for row in vcov),
        variance_kind=variance_kind,
        n_observations=n,
        n_independent_donors=G,
        df=df,
        bar_increment=0,
    )


@dataclass(frozen=True)
class PairedDonorContrastResult:
    group_a: str
    group_b: str
    n_paired_donors: int
    mean_delta: float
    se_delta: float
    t_stat: float
    p_value: float
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "group_a": self.group_a,
            "group_b": self.group_b,
            "n_paired_donors": self.n_paired_donors,
            "mean_delta": self.mean_delta,
            "se_delta": self.se_delta,
            "t_stat": self.t_stat,
            "p_value": self.p_value,
            "bar_increment": self.bar_increment,
        }


def paired_donor_contrast(
    scores_a: Mapping[str, float],
    scores_b: Mapping[str, float],
    *,
    group_a: str = "group_a",
    group_b: str = "group_b",
) -> PairedDonorContrastResult:
    """Direct paired donor-level contrast Delta_d = S_{d,A} - S_{d,B} (avoids comparing unpaired t-stats)."""
    shared = sorted(set(scores_a.keys()).intersection(scores_b.keys()))
    if len(shared) < 2:
        raise ValueError("Need at least 2 shared donors for a paired contrast.")
    deltas = np.array([float(scores_a[d]) - float(scores_b[d]) for d in shared], dtype=float)
    mean_d = float(np.mean(deltas))
    se_d = float(np.std(deltas, ddof=1) / np.sqrt(deltas.size))
    t_val = mean_d / se_d if se_d > 0.0 else 0.0
    p_val = float(2.0 * stats.t.sf(abs(t_val), df=deltas.size - 1))
    return PairedDonorContrastResult(
        group_a=group_a,
        group_b=group_b,
        n_paired_donors=deltas.size,
        mean_delta=mean_d,
        se_delta=se_d,
        t_stat=t_val,
        p_value=p_val,
        bar_increment=0,
    )
