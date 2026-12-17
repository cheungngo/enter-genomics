"""MR-701–MR-703: Multivariable MR-IVW, MVMR-Egger, and cis-MVMR with rank-deficiency guard."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import linalg as sp_linalg
from scipy import stats

from enter_mr.contracts.identification import IdentificationStatus
from enter_mr.contracts.missingness import Lifted, MissingReason
from enter_mr.identification.geometry import IdentificationReport, audit_design


@dataclass(frozen=True)
class MVMRResult:
    method_id: str
    exposure_names: tuple[str, ...]
    effects: dict[str, Lifted[float]]
    standard_errors: dict[str, Lifted[float]]
    p_values: dict[str, Lifted[float]]
    identification: IdentificationReport
    diagnostics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "exposure_names": list(self.exposure_names),
            "effects": {k: v.to_dict() for k, v in self.effects.items()},
            "standard_errors": {k: v.to_dict() for k, v in self.standard_errors.items()},
            "p_values": {k: v.to_dict() for k, v in self.p_values.items()},
            "identification": self.identification.to_dict(),
            "diagnostics": self.diagnostics,
        }


def mvmr_ivw(
    G: np.ndarray,
    se_G: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    *,
    exposure_names: tuple[str, ...] | None = None,
    min_conditional_f: float = 10.0,
) -> MVMRResult:
    """MR-701: MVMR-IVW refusing to return arbitrary minimum-norm estimates under rank deficiency (ENT311, MT-061)."""
    G_mat = np.asarray(G, dtype=np.float64)
    se_G_mat = np.asarray(se_G, dtype=np.float64)
    y = np.asarray(Gamma, dtype=np.float64)
    se_y = np.asarray(se_Gamma, dtype=np.float64)

    if G_mat.ndim != 2 or se_G_mat.shape != G_mat.shape:
        raise ValueError("G and se_G must be 2D arrays of identical shape (p, K).")
    p, k = G_mat.shape
    if y.shape != (p,) or se_y.shape != (p,):
        raise ValueError("Gamma and se_Gamma must be 1D arrays of length p.")
    names = exposure_names if exposure_names is not None else tuple(f"exposure_{i}" for i in range(k))

    ident = audit_design(G_mat, se_G_mat, se_outcome=se_y, exposure_names=names, min_conditional_f=min_conditional_f)
    if ident.status == IdentificationStatus.NOT_IDENTIFIED or ident.rank_report.numerical_rank < k:
        reason = MissingReason.INSUFFICIENT_INSTRUMENT_RANK
        msg = f"Rank-deficient exposure matrix (rank={ident.rank_report.numerical_rank} < K={k}); individual effects unidentified."
        return MVMRResult(
            method_id="mvmr_ivw",
            exposure_names=names,
            effects={n: Lifted.missing(reason, msg) for n in names},
            standard_errors={n: Lifted.missing(reason, msg) for n in names},
            p_values={n: Lifted.missing(reason, msg) for n in names},
            identification=ident,
            diagnostics={"rank_deficient": True, "estimable_contrasts": [list(c) for c in ident.estimable_contrasts]},
        )

    sw = 1.0 / se_y
    Gw = G_mat * sw[:, None]
    yw = y * sw
    # Audited QR-based least squares solve
    q_mat, r_mat = sp_linalg.qr(Gw, mode="economic")
    theta = sp_linalg.solve_triangular(r_mat, q_mat.T @ yw)
    resid = y - G_mat @ theta
    q_stat = float(np.sum((resid / se_y) ** 2))
    df = max(1, p - k)
    phi = max(1.0, q_stat / df) if p > k else 1.0
    r_inv = sp_linalg.solve_triangular(r_mat, np.eye(k))
    cov = phi * (r_inv @ r_inv.T)
    ses = np.sqrt(np.maximum(np.diag(cov), 1e-18))
    pvals = [float(2.0 * stats.norm.sf(abs(theta[i] / ses[i]))) for i in range(k)]

    return MVMRResult(
        method_id="mvmr_ivw",
        exposure_names=names,
        effects={n: Lifted.observed(float(theta[i])) for i, n in enumerate(names)},
        standard_errors={n: Lifted.observed(float(ses[i])) for i, n in enumerate(names)},
        p_values={n: Lifted.observed(pvals[i]) for i, n in enumerate(names)},
        identification=ident,
        diagnostics={
            "Q": q_stat,
            "df": df,
            "dispersion": phi,
            "condition_number": ident.rank_report.condition_number,
        },
    )


def cis_mvmr(
    G: np.ndarray,
    se_G: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    *,
    exposure_names: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """MR-703: Multivariable cis-MR reporting co-regulated / unresolved exposures without forcing a unique effector."""
    res = mvmr_ivw(G, se_G, Gamma, se_Gamma, exposure_names=exposure_names)
    k = len(res.exposure_names)
    ident = res.identification
    return {
        "candidate_molecular_exposures": k,
        "numerically_distinct_exposure_axes": ident.rank_report.numerical_rank,
        "strongly_identified_axes": ident.strength_report.adequately_supported_directions,
        "unresolved_coregulated_exposures": len(ident.strength_report.weak_exposures),
        "exposure_aliases": [list(a) for a in ident.rank_report.exposure_aliases],
        "mvmr_result": res.to_dict(),
    }
