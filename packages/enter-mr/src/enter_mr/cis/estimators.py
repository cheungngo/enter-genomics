"""MR-603–MR-606: Correlated cis-MR estimators (PCA-IVW, PC-GMM, AssociationRepresentation, reference contracts)."""

from __future__ import annotations

import math
from enum import Enum
from typing import Any

import numpy as np
from scipy import linalg as sp_linalg
from scipy import optimize, stats

from enter_mr.cis.ld import LocalLDMatrix
from enter_mr.contracts.assumptions import AssumptionLedger, AssumptionState
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import ConfidenceSet, IdentificationStatus
from enter_mr.contracts.missingness import Lifted, MissingReason
from enter_mr.contracts.results import ImplementationKind, MRResult
from enter_mr.numerical.linalg import canonical_sha256


class AssociationRepresentation(str, Enum):
    """MR-605: Mixing marginal/joint/conditional/projected without registered transform is an error."""

    MARGINAL = "marginal"
    JOINT = "joint"
    CONDITIONAL = "conditional"
    PROJECTED = "projected"


def _pca_projection(
    gamma: np.ndarray,
    se_Gamma: np.ndarray,
    ld: LocalLDMatrix,
    variance_threshold: float,
) -> tuple[np.ndarray, np.ndarray, int, float, float]:
    """Burgess et al. weighted PCA projection using predeclared variance threshold."""
    audit = ld.audit()
    if audit.has_material_negative_eigenvalues:
        raise ValueError(
            f"Material negative eigenvalue ({audit.min_eigenvalue:.3e}) in local LD matrix (ENT308)."
        )
    R = np.asarray(ld.matrix, dtype=np.float64)
    # Phi = diag(gamma / se_Gamma) R diag(gamma / se_Gamma)
    scale = gamma / se_Gamma
    Phi = np.outer(scale, scale) * R
    Phi = 0.5 * (Phi + Phi.T)
    eigvals, eigvecs = sp_linalg.eigh(Phi)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    pos_mask = eigvals > 1e-12
    eigvals = eigvals[pos_mask]
    eigvecs = eigvecs[:, pos_mask]
    if eigvals.size == 0:
        raise ValueError("No positive eigenvalues in weighted LD projection matrix.")

    cum = np.cumsum(eigvals) / np.sum(eigvals)
    k = int(np.searchsorted(cum, variance_threshold) + 1)
    k = max(1, min(k, eigvals.size))
    P = eigvecs[:, :k]
    retained_var = float(cum[k - 1])
    min_retained = float(eigvals[k - 1])
    # Projection weights W_proj = P^T diag(1 / se_Gamma)
    W_proj = P.T / se_Gamma[None, :]
    return W_proj, R, k, retained_var, min_retained


def pca_ivw(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    ld: LocalLDMatrix,
    estimand: EstimandContract,
    *,
    variance_threshold: float = 0.99,
    representation: AssociationRepresentation = AssociationRepresentation.MARGINAL,
    level: float = 0.95,
) -> MRResult:
    """MR-603: Principal-component IVW with predeclared variance-retention policy."""
    if representation != AssociationRepresentation.MARGINAL:
        raise ValueError(
            f"pca_ivw expects MARGINAL summary statistics, received {representation.value} (MR-605)."
        )
    g = np.asarray(gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()
    assumptions.set("ld_specification", AssumptionState.EMPIRICALLY_SUPPORTED, "Predeclared weighted PCA projection")

    W_proj, R, k, retained_var, min_eig = _pca_projection(g, se_G, ld, variance_threshold)
    sigma_y = np.outer(se_G, se_G) * R
    g_p = W_proj @ g
    G_p = W_proj @ G
    S_p = W_proj @ sigma_y @ W_proj.T
    S_p = 0.5 * (S_p + S_p.T)

    sol_g = sp_linalg.solve(S_p, g_p, assume_a="pos")
    sol_G = sp_linalg.solve(S_p, G_p, assume_a="pos")
    denom = float(g_p @ sol_g)
    if denom <= 1e-18:
        return MRResult(
            method_id="pca_ivw",
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Projected exposure norm is zero"),
            standard_error=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Projected exposure norm is zero"),
            p_value=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "Projected exposure norm is zero"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="pca_ivw"),
            identification=IdentificationStatus.NOT_IDENTIFIED,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    theta = float((g_p @ sol_G) / denom)
    resid = G_p - theta * g_p
    q_stat = float(resid @ sp_linalg.solve(S_p, resid, assume_a="pos"))
    phi = max(1.0, q_stat / max(1, k - 1)) if k > 1 else 1.0
    se_theta = math.sqrt(phi / denom)
    p_val = float(2.0 * stats.norm.sf(abs(theta / se_theta)))
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    cset = ConfidenceSet.bounded(theta - z_crit * se_theta, theta + z_crit * se_theta, level=level, method="pca_ivw")

    return MRResult(
        method_id="pca_ivw",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        estimand=estimand,
        effect=Lifted.observed(theta),
        standard_error=Lifted.observed(se_theta),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS,
        assumptions=assumptions,
        heterogeneity={"Q": q_stat, "df": max(0, k - 1), "overdispersion": phi},
        diagnostics={
            "retained_dimension": k,
            "retained_weighted_variance": retained_var,
            "minimum_retained_eigenvalue": min_eig,
            "projection_matrix_digest": canonical_sha256(W_proj),
            "variance_threshold_policy": variance_threshold,
        },
        claim_ceiling="CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS",
    )


def pc_gmm(
    gamma: np.ndarray,
    se_gamma: np.ndarray,
    Gamma: np.ndarray,
    se_Gamma: np.ndarray,
    ld: LocalLDMatrix,
    estimand: EstimandContract,
    *,
    variance_threshold: float = 0.99,
    overdispersion: float = 0.0,
    level: float = 0.95,
) -> MRResult:
    """MR-603: Continuously Updating Principal-Component GMM (distinct from PCA-IVW).

    Minimizes Q_CUE(theta) = (G_p - theta g_p)^T V_p(theta)^-1 (G_p - theta g_p)
    where V_p(theta) = S_Y,p + theta^2 S_X,p + overdispersion * I.
    """
    g = np.asarray(gamma, dtype=np.float64)
    se_g = np.asarray(se_gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    se_G = np.asarray(se_Gamma, dtype=np.float64)
    assumptions = AssumptionLedger.default_classical()
    assumptions.set("ld_specification", AssumptionState.EMPIRICALLY_SUPPORTED, "Predeclared PC-GMM CUE projection")

    W_proj, R, k, retained_var, min_eig = _pca_projection(g, se_G, ld, variance_threshold)
    S_y = W_proj @ (np.outer(se_G, se_G) * R) @ W_proj.T
    S_x = W_proj @ (np.outer(se_g, se_g) * R) @ W_proj.T
    S_y = 0.5 * (S_y + S_y.T)
    S_x = 0.5 * (S_x + S_x.T)
    g_p = W_proj @ g
    G_p = W_proj @ G
    eye_k = np.eye(k, dtype=np.float64)

    def _cue_obj(th: float) -> float:
        r = G_p - th * g_p
        V = S_y + (th * th) * S_x + overdispersion * eye_k
        sol = sp_linalg.solve(V, r, assume_a="pos")
        return float(r @ sol)

    # Initial guess from PCA-IVW
    init_denom = float(g_p @ sp_linalg.solve(S_y, g_p, assume_a="pos"))
    init_th = float((g_p @ sp_linalg.solve(S_y, G_p, assume_a="pos")) / init_denom) if init_denom > 1e-18 else 0.0
    res = optimize.minimize_scalar(_cue_obj, bracket=(init_th - 2.0, init_th, init_th + 2.0), method="brent")
    if not res.success or not math.isfinite(float(res.x)):
        return MRResult(
            method_id="pc_gmm",
            implementation_kind=ImplementationKind.NATIVE_EXTENSION,
            estimand=estimand,
            effect=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "PC-GMM CUE optimizer failed to converge"),
            standard_error=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "PC-GMM CUE optimizer failed to converge"),
            p_value=Lifted.missing(MissingReason.OPTIMIZER_FAILED, "PC-GMM CUE optimizer failed to converge"),
            confidence_set=ConfidenceSet.unavailable(level=level, method="pc_gmm"),
            identification=IdentificationStatus.NOT_IDENTIFIED,
            assumptions=assumptions,
            claim_ceiling="NOT_IDENTIFIED",
        )

    theta = float(res.x)
    V_hat = S_y + (theta * theta) * S_x + overdispersion * eye_k
    info = float(g_p @ sp_linalg.solve(V_hat, g_p, assume_a="pos"))
    se_theta = math.sqrt(1.0 / max(info, 1e-18))
    p_val = float(2.0 * stats.norm.sf(abs(theta / se_theta)))
    z_crit = float(stats.norm.ppf(0.5 + 0.5 * level))
    cset = ConfidenceSet.bounded(theta - z_crit * se_theta, theta + z_crit * se_theta, level=level, method="pc_gmm")

    return MRResult(
        method_id="pc_gmm",
        implementation_kind=ImplementationKind.NATIVE_EXTENSION,
        estimand=estimand,
        effect=Lifted.observed(theta),
        standard_error=Lifted.observed(se_theta),
        p_value=Lifted.observed(p_val),
        confidence_set=cset,
        identification=IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS,
        assumptions=assumptions,
        heterogeneity={"Q_CUE": float(res.fun), "df": max(0, k - 1), "overdispersion": overdispersion},
        diagnostics={
            "retained_dimension": k,
            "retained_weighted_variance": retained_var,
            "minimum_retained_eigenvalue": min_eig,
            "projection_matrix_digest": canonical_sha256(W_proj),
            "estimator_form": "continuously_updating_gmm",
        },
        claim_ceiling="CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS",
    )
