"""Quarantined (ADR-005) reference sensitivity, target resolution, refinement, metric-aware coverage, and URC algorithms.

Implements:
- EG-ALG-11B (ENTER-REFBREAK): Exact sign-reversal perturbation radius with quadratic remainder
- EG-ALG-12B (ENTER-TRES): Sharp target identification interval under bounded latent norm
- EG-ALG-12C (ENTER-NRES): Noise-aware optimal linear recovery radius & 5-state classification
- EG-ALG-15B (ENTER-MINREFINE): Exact one-observation and subset refinement gain
- EG-ALG-20  (ENTER-METRIC-RESOLVE): Metric-aware representation-invariant target coverage
- EG-ALG-21  (ENTER-URC): Unified resolution-noise-representation certificate

All outputs carry ``experimental=True``, ``adr_005_quarantined=True``, and ``bar_increment=0``.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
from scipy.optimize import minimize_scalar

from enter_genomics.version import BAR_INCREMENT


# ---------------------------------------------------------------------------
# EG-ALG-11B — ENTER-REFBREAK
# ---------------------------------------------------------------------------

def reference_sign_breakdown_radius(
    theta_0: float,
    gradient: Sequence[float],
    epsilon: float | None = None,
    hessian_bound_m: float = 0.0,
) -> dict[str, Any]:
    """EG-ALG-11B (ENTER-REFBREAK): Exact affine sign-reversal radius & quadratic remainder certificate."""
    t0 = float(theta_0)
    g = np.asarray(gradient, dtype=float).ravel()
    g_norm = float(np.linalg.norm(g))
    m_val = float(hessian_bound_m)
    if m_val < 0.0:
        raise ValueError("Nonlinear remainder bound M must be >= 0.")

    if g_norm == 0.0:
        eps_star = math.inf if t0 != 0.0 else 0.0
    else:
        eps_star = abs(t0) / g_norm

    if m_val > 0.0:
        eps_cert = (math.sqrt(g_norm * g_norm + 2.0 * m_val * abs(t0)) - g_norm) / m_val
    else:
        eps_cert = eps_star

    interval: list[float] | None = None
    sign_status: str | None = None
    if epsilon is not None:
        eps = float(epsilon)
        if eps < 0.0:
            raise ValueError("Perturbation budget epsilon must be >= 0.")
        rad = eps * g_norm + 0.5 * m_val * eps * eps
        lo, hi = t0 - rad, t0 + rad
        interval = [lo, hi]
        if lo > 1e-12 or hi < -1e-12:
            sign_status = "STABLE"
        elif abs(lo) <= 1e-12 or abs(hi) <= 1e-12:
            sign_status = "BOUNDARY"
        else:
            sign_status = "UNRESOLVED"

    return {
        "algorithm_id": "EG-ALG-11B",
        "algorithm_name": "ENTER-REFBREAK",
        "theta_0": t0,
        "gradient_norm": g_norm,
        "hessian_bound_m": m_val,
        "affine_breakdown_radius": eps_star,
        "certified_radius": eps_cert,
        "epsilon": epsilon,
        "attainable_interval": interval,
        "sign_status": sign_status,
        "certificate_kind": "deterministic_sensitivity_certificate",
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-12B — ENTER-TRES
# ---------------------------------------------------------------------------

def exact_target_resolution_interval(
    A: np.ndarray | Sequence[Sequence[float]],
    y: np.ndarray | Sequence[float],
    c: np.ndarray | Sequence[float],
    bound_b: float,
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """EG-ALG-12B (ENTER-TRES): Exact target identification interval I_tau = c^T x0 +/- ||P_N c|| sqrt(B^2 - ||x0||^2)."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    y_vec = np.asarray(y, dtype=float).ravel()
    c_vec = np.asarray(c, dtype=float).ravel()
    b_val = float(bound_b)
    if a_mat.shape[0] != y_vec.shape[0] or a_mat.shape[1] != c_vec.shape[0]:
        raise ValueError("Incompatible shapes for A, y, c.")

    a_pinv = np.linalg.pinv(a_mat, rcond=rcond)
    x0 = a_pinv @ y_vec
    residual = float(np.linalg.norm(a_mat @ x0 - y_vec))
    x0_norm = float(np.linalg.norm(x0))
    if residual > 1e-8 * max(1.0, float(np.linalg.norm(y_vec))):
        raise ValueError(f"Linear system y = A x is inconsistent (residual={residual:.3e}).")
    if b_val < x0_norm - 1e-12:
        raise ValueError(f"Latent norm bound B={b_val} is smaller than minimum-norm solution ||x0||={x0_norm:.6f}.")

    p_n = np.eye(a_mat.shape[1]) - a_pinv @ a_mat
    p_n_c = p_n @ c_vec
    p_n_c_norm = float(np.linalg.norm(p_n_c))
    c_norm = float(np.linalg.norm(c_vec))
    kappa_c = 1.0 - (p_n_c_norm ** 2) / (c_norm ** 2) if c_norm > 0.0 else 0.0
    kappa_c = max(0.0, min(1.0, kappa_c))

    rem_norm = math.sqrt(max(0.0, b_val * b_val - x0_norm * x0_norm))
    center = float(c_vec @ x0)
    half_width = p_n_c_norm * rem_norm
    return {
        "algorithm_id": "EG-ALG-12B",
        "algorithm_name": "ENTER-TRES",
        "center": center,
        "half_width": half_width,
        "width": 2.0 * half_width,
        "interval": [center - half_width, center + half_width],
        "target_norm": c_norm,
        "coverage_kappa_c": kappa_c,
        "remaining_latent_norm": rem_norm,
        "min_norm_solution_norm": x0_norm,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-12C — ENTER-NRES (exact convex solver via SVD + 1D scalar optimization)
# ---------------------------------------------------------------------------

def _solve_nres_euclidean(a_mat: np.ndarray, c_vec: np.ndarray, b_val: float, eta: float) -> tuple[float, np.ndarray, float]:
    """Solve R*(c) = min_q [ B ||c - A^T q||_2 + eta ||q||_2 ] exactly via SVD reduction."""
    m, d = a_mat.shape
    c_norm = float(np.linalg.norm(c_vec))
    if c_norm == 0.0:
        return 0.0, np.zeros(m, dtype=float), 0.0

    u, s, vt = np.linalg.svd(a_mat, full_matrices=False)
    # Transform c into V-basis: c_par = Vt @ c, c_perp_sq = ||c||^2 - ||c_par||^2
    c_par = vt @ c_vec
    c_perp_sq = max(0.0, float(c_norm * c_norm - np.dot(c_par, c_par)))

    # Trivial q = 0 candidate gives B * ||c||_2
    best_val = b_val * c_norm
    best_q = np.zeros(m, dtype=float)

    if eta <= 0.0:
        # Noiseless limit: q_i = c_par_i / s_i for s_i > tol
        tol = 1e-12 * (s[0] if len(s) else 1.0)
        q_u = np.where(s > tol, c_par / np.where(s > tol, s, 1.0), 0.0)
        q_opt = u @ q_u
        val = b_val * float(np.linalg.norm(c_vec - a_mat.T @ q_opt))
        return val, q_opt, float(np.linalg.norm(q_opt))

    # Exact dual reformulation:
    # min_q B ||c - A^T q|| + eta ||q|| = min_{lambda >= 0}  [with q(lambda) = (A A^T + lambda I)^-1 A c]
    # Because optimality condition for any interior (nonzero) q satisfies:
    # (B / ||r||) A (A^T q - c) + (eta / ||q||) q = 0  =>  (A A^T + mu I) q = A c for scalar mu = (eta ||r||)/(B ||q||) >= 0!
    # In SVD coordinates: q_u(mu)_i = (s_i * c_par_i) / (s_i^2 + mu).
    def _obj_log_mu(log_mu: float) -> float:
        mu = math.exp(log_mu)
        q_u = (s * c_par) / (s * s + mu)
        res_par = c_par - s * q_u
        r_norm = math.sqrt(max(0.0, c_perp_sq + float(np.dot(res_par, res_par))))
        q_norm = float(np.linalg.norm(q_u))
        return b_val * r_norm + eta * q_norm

    # Evaluate endpoints (mu -> 0 and mu -> inf) and dense grid + Brent refinement
    grid = np.linspace(-30.0, 30.0, 121)
    vals = [_obj_log_mu(x) for x in grid]
    idx = int(np.argmin(vals))
    lo = grid[max(0, idx - 1)]
    hi = grid[min(len(grid) - 1, idx + 1)]
    opt = minimize_scalar(_obj_log_mu, bounds=(lo, hi), method="bounded", options={"xatol": 1e-12})
    mu_opt = math.exp(float(opt.x))
    q_u_opt = (s * c_par) / (s * s + mu_opt)
    q_cand = u @ q_u_opt
    val_cand = b_val * float(np.linalg.norm(c_vec - a_mat.T @ q_cand)) + eta * float(np.linalg.norm(q_cand))
    if val_cand < best_val:
        best_val = val_cand
        best_q = q_cand

    # Also check exact mu = 0 (minimum-norm pseudo-inverse)
    tol = 1e-12 * (s[0] if len(s) else 1.0)
    q_u_0 = np.where(s > tol, c_par / np.where(s > tol, s, 1.0), 0.0)
    q_0 = u @ q_u_0
    val_0 = b_val * float(np.linalg.norm(c_vec - a_mat.T @ q_0)) + eta * float(np.linalg.norm(q_0))
    if val_0 < best_val:
        best_val = val_0
        best_q = q_0

    return float(best_val), best_q, float(np.linalg.norm(best_q))


def noise_aware_target_resolution(
    A: np.ndarray | Sequence[Sequence[float]],
    c: np.ndarray | Sequence[float],
    bound_b: float,
    noise_eta: float,
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """EG-ALG-12C (ENTER-NRES): Optimal uniform linear recovery radius & 5-level classification."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    c_vec = np.asarray(c, dtype=float).ravel()
    b_val, eta = float(bound_b), float(noise_eta)
    if b_val <= 0.0 or eta < 0.0:
        raise ValueError("Require bound_b > 0 and noise_eta >= 0.")
    c_norm = float(np.linalg.norm(c_vec))
    if c_norm == 0.0:
        return {
            "algorithm_id": "EG-ALG-12C",
            "algorithm_name": "ENTER-NRES",
            "coverage_kappa_c": 0.0,
            "optimal_radius": 0.0,
            "normalized_resolution_q": 0.0,
            "classification": "NUMERICALLY_UNRESOLVED",
            "experimental": True,
            "adr_005_quarantined": True,
            "bar_increment": BAR_INCREMENT,
        }

    a_pinv = np.linalg.pinv(a_mat, rcond=rcond)
    p_n_c = (np.eye(a_mat.shape[1]) - a_pinv @ a_mat) @ c_vec
    kappa_c = max(0.0, min(1.0, 1.0 - float(np.dot(p_n_c, p_n_c)) / (c_norm * c_norm)))

    r_star, q_opt, q_norm = _solve_nres_euclidean(a_mat, c_vec, b_val, eta)
    baseline = b_val * c_norm
    ratio = min(1.0, r_star / baseline) if baseline > 0 else 1.0
    q_res = max(0.0, 1.0 - ratio * ratio)

    if kappa_c <= 1e-9:
        cls = "STRUCTURALLY_UNIDENTIFIED"
    elif kappa_c < 1.0 - 1e-9:
        cls = "PARTIALLY_IDENTIFIED"
    elif ratio >= 0.999999:
        cls = "STRUCTURALLY_IDENTIFIED_BUT_NOISE_LIMITED"
    else:
        cls = "STRUCTURALLY_IDENTIFIED_AND_STABLE"

    return {
        "algorithm_id": "EG-ALG-12C",
        "algorithm_name": "ENTER-NRES",
        "coverage_kappa_c": kappa_c,
        "optimal_radius": r_star,
        "structural_term": b_val * float(np.linalg.norm(c_vec - a_mat.T @ q_opt)),
        "noise_term": eta * q_norm,
        "normalized_resolution_q": q_res,
        "classification": cls,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-15B — ENTER-MINREFINE
# ---------------------------------------------------------------------------

def one_observation_refinement_gain(
    A: np.ndarray | Sequence[Sequence[float]],
    c: np.ndarray | Sequence[float],
    new_row: np.ndarray | Sequence[float],
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """EG-ALG-15B (ENTER-MINREFINE): Exact structural coverage gain Delta kappa_c(a) = (u^T v)^2 / (||c||^2 ||v||^2)."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    c_vec = np.asarray(c, dtype=float).ravel()
    a_new = np.asarray(new_row, dtype=float).ravel()
    c_norm_sq = float(np.dot(c_vec, c_vec))
    if c_norm_sq == 0.0:
        raise ValueError("Target vector c must be nonzero.")

    p_n = np.eye(a_mat.shape[1]) - np.linalg.pinv(a_mat, rcond=rcond) @ a_mat
    u = p_n @ c_vec
    v = p_n @ a_new
    v_norm_sq = float(np.dot(v, v))
    orig_cov = max(0.0, min(1.0, 1.0 - float(np.dot(u, u)) / c_norm_sq))
    if v_norm_sq <= 1e-24:
        gain = 0.0
    else:
        uv = float(np.dot(u, v))
        gain = (uv * uv) / (c_norm_sq * v_norm_sq)
    final_cov = max(0.0, min(1.0, orig_cov + gain))
    return {
        "algorithm_id": "EG-ALG-15B",
        "algorithm_name": "ENTER-MINREFINE",
        "original_coverage": orig_cov,
        "coverage_gain": gain,
        "final_coverage": final_cov,
        "row_redundant": bool(v_norm_sq <= 1e-24),
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


def subset_refinement_gain(
    A: np.ndarray | Sequence[Sequence[float]],
    c: np.ndarray | Sequence[float],
    candidate_rows: Sequence[Sequence[float]],
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """Compute individual vs joint coverage gain, explicitly flagging super-additive (non-submodular) synergy."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    c_vec = np.asarray(c, dtype=float).ravel()
    c_norm_sq = float(np.dot(c_vec, c_vec))
    p_n = np.eye(a_mat.shape[1]) - np.linalg.pinv(a_mat, rcond=rcond) @ a_mat
    orig_cov = max(0.0, min(1.0, 1.0 - float(np.dot(p_n @ c_vec, p_n @ c_vec)) / c_norm_sq))

    indiv = [one_observation_refinement_gain(a_mat, c_vec, r, rcond=rcond)["coverage_gain"] for r in candidate_rows]
    if candidate_rows:
        a_aug = np.vstack([a_mat, np.atleast_2d(np.asarray(candidate_rows, dtype=float))])
    else:
        a_aug = a_mat
    p_n_aug = np.eye(a_aug.shape[1]) - np.linalg.pinv(a_aug, rcond=rcond) @ a_aug
    joint_cov = max(0.0, min(1.0, 1.0 - float(np.dot(p_n_aug @ c_vec, p_n_aug @ c_vec)) / c_norm_sq))
    joint_gain = max(0.0, joint_cov - orig_cov)
    sum_indiv = sum(indiv)
    synergy_ratio = (joint_gain / sum_indiv) if sum_indiv > 1e-15 else (math.inf if joint_gain > 0 else 1.0)
    return {
        "algorithm_id": "EG-ALG-15B",
        "algorithm_name": "ENTER-MINREFINE",
        "original_coverage": orig_cov,
        "individual_gains": indiv,
        "joint_gain": joint_gain,
        "final_coverage": joint_cov,
        "synergy_ratio": synergy_ratio,
        "non_submodular_synergy": bool(joint_gain > sum_indiv + 1e-9),
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-20 — ENTER-METRIC-RESOLVE
# ---------------------------------------------------------------------------

def metric_aware_target_coverage(
    A: np.ndarray | Sequence[Sequence[float]],
    c: np.ndarray | Sequence[float],
    metric_g: np.ndarray | Sequence[Sequence[float]],
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """EG-ALG-20 (ENTER-METRIC-RESOLVE): Coordinate-invariant coverage kappa_{c,G} under declared metric G > 0."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    c_vec = np.asarray(c, dtype=float).ravel()
    g_mat = np.atleast_2d(np.asarray(metric_g, dtype=float))
    if g_mat.shape != (c_vec.shape[0], c_vec.shape[0]):
        raise ValueError("metric_g must be square matching target dimension.")
    eigvals = np.linalg.eigvalsh(0.5 * (g_mat + g_mat.T))
    if float(np.min(eigvals)) <= 0.0:
        raise ValueError("Declared parameter metric G must be strictly positive definite.")

    g_inv_c = np.linalg.solve(g_mat, c_vec)
    denom = float(c_vec @ g_inv_c)
    if denom <= 0.0:
        raise ValueError("Target vector c must be nonzero.")
    g_inv_at = np.linalg.solve(g_mat, a_mat.T)
    gram = a_mat @ g_inv_at
    ag_c = a_mat @ g_inv_c
    num = float(ag_c @ (np.linalg.pinv(gram, rcond=rcond) @ ag_c))
    kappa_g = max(0.0, min(1.0, num / denom))

    # Also compute ordinary Euclidean coverage for explicit comparison
    p_n_euc = np.eye(a_mat.shape[1]) - np.linalg.pinv(a_mat, rcond=rcond) @ a_mat
    c_norm_sq = float(np.dot(c_vec, c_vec))
    kappa_euc = max(0.0, min(1.0, 1.0 - float(np.dot(p_n_euc @ c_vec, p_n_euc @ c_vec)) / c_norm_sq))

    return {
        "algorithm_id": "EG-ALG-20",
        "algorithm_name": "ENTER-METRIC-RESOLVE",
        "metric_aware_coverage": kappa_g,
        "euclidean_coverage": kappa_euc,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-21 — ENTER-URC
# ---------------------------------------------------------------------------

def unified_resolution_certificate(
    A: np.ndarray | Sequence[Sequence[float]],
    c: np.ndarray | Sequence[float],
    bound_b: float,
    noise_eta: float,
    metric_g: np.ndarray | Sequence[Sequence[float]] | None = None,
    noise_sigma: np.ndarray | Sequence[Sequence[float]] | None = None,
    rcond: float = 1e-12,
) -> dict[str, Any]:
    """EG-ALG-21 (ENTER-URC): Unified resolution-noise-representation certificate R*_{G,Sigma}(c) and Q(c)."""
    a_mat = np.atleast_2d(np.asarray(A, dtype=float))
    c_vec = np.asarray(c, dtype=float).ravel()
    m, d = a_mat.shape
    b_val, eta = float(bound_b), float(noise_eta)
    g_mat = np.eye(d, dtype=float) if metric_g is None else np.atleast_2d(np.asarray(metric_g, dtype=float))
    sig_mat = np.eye(m, dtype=float) if noise_sigma is None else np.atleast_2d(np.asarray(noise_sigma, dtype=float))

    # Symmetrize & Cholesky-whiten: G = L_G L_G^T, Sigma = L_S L_S^T
    # Set c_tilde = L_G^{-1} c, q_tilde = L_S^T q, A_tilde = L_S^{-1} A L_G^{-T}
    # Then ||c_tilde - A_tilde^T q_tilde||_2 = sqrt((c - A^T q)^T G^{-1} (c - A^T q))
    # and ||q_tilde||_2 = sqrt(q^T Sigma q) — exact reduction to Euclidean NRES!
    l_g = np.linalg.cholesky(0.5 * (g_mat + g_mat.T))
    l_s = np.linalg.cholesky(0.5 * (sig_mat + sig_mat.T))
    c_tilde = np.linalg.solve(l_g, c_vec)
    # A_tilde = L_S^{-1} A L_G^{-T}
    a_right = np.linalg.solve(l_g, a_mat.T).T
    a_tilde = np.linalg.solve(l_s, a_right)

    r_star, _, _ = _solve_nres_euclidean(a_tilde, c_tilde, b_val, eta)
    cov_info = metric_aware_target_coverage(a_mat, c_vec, g_mat, rcond=rcond)
    kappa_g = cov_info["metric_aware_coverage"]
    c_g_norm = float(np.linalg.norm(c_tilde))
    baseline = b_val * c_g_norm
    ratio = min(1.0, r_star / baseline) if baseline > 0.0 else 1.0
    q_c = max(0.0, min(kappa_g, 1.0 - ratio * ratio))

    return {
        "algorithm_id": "EG-ALG-21",
        "algorithm_name": "ENTER-URC",
        "optimal_radius": r_star,
        "metric_aware_coverage": kappa_g,
        "normalized_resolution_q": q_c,
        "noise_eta": eta,
        "bound_b": b_val,
        "certificate_kind": "deterministic_resolution_noise_representation_certificate",
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }
