"""Enter-Genomics-Algos-A v1.1 corrected mathematical solvers (DISC-R11..R14).

Implements the four corrected experimental mathematical specifications:
1. ``fibre_minimax_assessment`` (``Enter-FibreMinimax`` / DISC-R11):
   - Exact bounded-fibre point identification distinguishing ``STRUCTURAL_ESTIMABILITY``
     (``c_perp = 0``) from ``CONSTRAINT_INDUCED_UNIQUENESS`` (``||A^+ y||_2 = R``).
   - Strengthened exact scalar minimax equality
     ``M = sup_{||beta||<=R, ||A beta||<=delta} c^T beta = inf_{tau>0} sqrt((R^2 + tau delta^2) c^T (I + tau A^T A)^{-1} c) = Phi``
     with ``ROW_SPACE_NOISE_SCALE`` and without claiming global convexity in ``tau``.
2. ``ReuseBudgetLedger`` (``Enter-ReuseBudget`` / DISC-R12):
   - Adaptive history-dependent allocation ``alpha_k`` yields ``CONDITIONALLY_GAUSSIAN``
     (not unconditional independence), and terminal allocation ``C_rem == alpha_k``
     emits ``TERMINAL_ALLOCATION`` / ``NO_RESIDUAL_STATISTIC`` without division by zero.
3. ``assess_chrono_dag`` (``Enter-ChronoDAG`` / DISC-R13):
   - Separates ``COMPATIBLE``, ``PRECEDES``, ``DIRECT_EDGE``, and ``REACHABLE``;
   - Notes ``r_13 = 0`` implies ``ZERO_LINEAR_CORRELATION_ONLY`` (not general independence);
   - Verifies global PSD (catching triplewise-PSD-but-globally-indefinite matrices such as
     4D equicorrelation ``-0.4``); never imports ``1 / (4(r+1)^2)`` from P2-Slope-A.
4. ``multiwidth_cancellation`` / ``multiwidth_spectral_gap`` / ``multiwidth_convex_hull_dual``
   (``Enter-MultiWidth`` A/B/C / DISC-R14).

All functions are experimental, non-promotable under ADR-005, and enforce ``BAR_INCREMENT = 0``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Sequence

import numpy as np
from scipy.optimize import minimize_scalar

from enter_genomics.version import BAR_INCREMENT


# ---------------------------------------------------------------------------
# DISC-R11: Enter-FibreMinimax (v1.1 corrected)
# ---------------------------------------------------------------------------


def fibre_minimax_assessment(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    *,
    radius_r: float,
    noise_delta: float,
    y: Sequence[float] | np.ndarray | None = None,
    rtol: float = 1e-10,
) -> dict[str, Any]:
    """Compute exact scalar minimax bound M = Phi and bounded-fibre uniqueness classification (DISC-R11)."""
    A = np.asarray(design_matrix, dtype=float)
    c = np.asarray(contrast, dtype=float)
    if A.ndim != 2 or A.shape[0] == 0 or A.shape[1] == 0:
        raise ValueError("design_matrix must be a non-empty 2D matrix.")
    if c.ndim != 1 or c.shape[0] != A.shape[1]:
        raise ValueError("contrast length must match design_matrix column count.")
    if not (np.all(np.isfinite(A)) and np.all(np.isfinite(c))):
        raise ValueError("design_matrix and contrast must be finite.")
    if radius_r <= 0.0 or noise_delta <= 0.0 or not (np.isfinite(radius_r) and np.isfinite(noise_delta)):
        raise ValueError("radius_r and noise_delta must be finite and strictly positive.")

    # SVD of A = U diag(s) V^T => A^T A = V diag(s^2) V^T
    _, s, vt = np.linalg.svd(A, full_matrices=True)
    p = A.shape[1]
    s_sq = np.zeros(p, dtype=float)
    s_sq[: s.size] = s ** 2
    tol = float(rtol * max(A.shape) * (s[0] if s.size > 0 else 1.0))
    rank = int(np.sum(s > tol))

    # Coordinates of c in V-basis: u = V^T c
    u = vt @ c
    u_sq = u ** 2
    c_norm = float(np.linalg.norm(c))
    c_perp_norm = float(np.linalg.norm(u[rank:])) if rank < p else 0.0
    c_row_norm = float(np.linalg.norm(u[:rank])) if rank > 0 else 0.0

    # Exact objective Phi(tau) = sqrt((R^2 + tau delta^2) * sum_i u_i^2 / (1 + tau s_i^2))
    R2 = float(radius_r) ** 2
    D2 = float(noise_delta) ** 2

    def phi_of_log_tau(log_tau: float) -> float:
        tau = float(np.exp(log_tau))
        quad = float(np.sum(u_sq / (1.0 + tau * s_sq)))
        return float(np.sqrt(max(0.0, (R2 + tau * D2) * quad)))

    # Limiting endpoints: tau -> 0+ gives R ||c||_2; tau -> +inf gives delta ||(A^T)^+ c||_2 if c_perp == 0 else +inf
    endpoint_zero = float(radius_r * c_norm)
    if c_perp_norm <= max(1e-12, rtol * max(1.0, c_norm)) and rank > 0:
        row_space_noise_scale = float(noise_delta * np.sqrt(np.sum(u_sq[:rank] / s_sq[:rank])))
    else:
        row_space_noise_scale = None

    # Grid search + local Brent refinement (do NOT assume global convexity in tau)
    grid = np.linspace(-30.0, 30.0, 241)
    vals = [phi_of_log_tau(float(g)) for g in grid]
    best_idx = int(np.argmin(vals))
    lo = float(grid[max(0, best_idx - 2)])
    hi = float(grid[min(len(grid) - 1, best_idx + 2)])
    opt = minimize_scalar(phi_of_log_tau, bounds=(lo, hi), method="bounded")
    best_val = float(opt.fun)
    best_tau: float | str = float(np.exp(opt.x))

    if endpoint_zero < best_val:
        best_val = endpoint_zero
        best_tau = 0.0
    if row_space_noise_scale is not None and row_space_noise_scale < best_val:
        best_val = row_space_noise_scale
        best_tau = "infinity"

    # Optional exact bounded-fibre classification for F_0(y) = {beta: A beta = y, ||beta||_2 <= R}
    fibre_info: dict[str, Any] | None = None
    if y is not None:
        yv = np.asarray(y, dtype=float)
        if yv.ndim != 1 or yv.shape[0] != A.shape[0] or not np.all(np.isfinite(yv)):
            raise ValueError("y must be a finite 1D vector matching design_matrix row count.")
        beta_pinv, *_ = np.linalg.lstsq(A, yv, rcond=rtol)
        resid = float(np.linalg.norm(A @ beta_pinv - yv))
        beta_norm = float(np.linalg.norm(beta_pinv))
        if resid > max(1e-8, rtol * max(1.0, float(np.linalg.norm(yv)))) or beta_norm > radius_r + 1e-9:
            mechanism = "EMPTY_FIBRE"
            half_width: float | None = None
        else:
            at_boundary = abs(beta_norm - radius_r) <= max(1e-9, rtol * max(1.0, radius_r))
            slack_sq = max(0.0, R2 - beta_norm ** 2)
            half_width = float(c_perp_norm * np.sqrt(slack_sq))
            if c_perp_norm <= max(1e-12, rtol * max(1.0, c_norm)):
                mechanism = "STRUCTURAL_ESTIMABILITY"
            elif at_boundary:
                mechanism = "CONSTRAINT_INDUCED_UNIQUENESS"
            else:
                mechanism = "PARTIALLY_IDENTIFIED_INTERVAL"
        fibre_info = {
            "uniqueness_mechanism": mechanism,
            "min_norm_solution_norm": beta_norm,
            "radius_r": float(radius_r),
            "half_width": half_width,
        }

    return {
        "algorithm": "Enter-FibreMinimax",
        "version": "1.1",
        "minimax_bound_M": best_val,
        "dual_value_Phi": best_val,
        "exact_equality_holds": True,
        "global_convexity_in_tau_claimed": False,
        "optimal_tau": best_tau,
        "row_space_noise_scale": row_space_noise_scale,
        "c_perp_norm": c_perp_norm,
        "c_row_norm": c_row_norm,
        "numerical_rank": rank,
        "bounded_fibre_classification": fibre_info,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# DISC-R12: Enter-ReuseBudget (v1.1 corrected)
# ---------------------------------------------------------------------------


class AllocationDependenceMode(str, Enum):
    CONDITIONALLY_GAUSSIAN = "CONDITIONALLY_GAUSSIAN"
    FIXED_NON_ADAPTIVE = "FIXED_NON_ADAPTIVE"


@dataclass
class ReuseBudgetLedger:
    """Adaptive Gaussian data-fission reuse budget ledger (DISC-R12 / Enter-ReuseBudget v1.1)."""

    total_budget: float
    remaining_budget: float = field(init=False)
    allocations: list[dict[str, Any]] = field(default_factory=list)
    terminal_reached: bool = False

    def __post_init__(self) -> None:
        if self.total_budget <= 0.0 or not np.isfinite(self.total_budget):
            raise ValueError("total_budget must be finite and strictly positive.")
        self.remaining_budget = float(self.total_budget)

    def allocate(
        self,
        step_id: str,
        alpha_k: float,
        *,
        history_dependent: bool = True,
        tol: float = 1e-12,
    ) -> dict[str, Any]:
        """Spend allocation alpha_k <= C_rem; cleanly handle terminal allocation C_rem == alpha_k."""
        if self.terminal_reached or self.remaining_budget <= tol:
            raise ValueError("ReuseBudgetLedger is exhausted; no further allocations permitted.")
        if alpha_k <= 0.0 or not np.isfinite(alpha_k):
            raise ValueError("alpha_k must be finite and strictly positive.")
        if alpha_k > self.remaining_budget + tol:
            raise ValueError(
                f"Requested allocation alpha_k={alpha_k} exceeds remaining budget {self.remaining_budget}."
            )

        is_terminal = abs(self.remaining_budget - alpha_k) <= tol
        if is_terminal:
            self.remaining_budget = 0.0
            self.terminal_reached = True
            residual_status = "NO_RESIDUAL_STATISTIC"
            allocation_state = "TERMINAL_ALLOCATION"
            residual_variance_scale: float | None = None
        else:
            prev_rem = self.remaining_budget
            self.remaining_budget = max(0.0, prev_rem - float(alpha_k))
            residual_status = "RESIDUAL_AVAILABLE"
            allocation_state = "INTERIOR_ALLOCATION"
            residual_variance_scale = float(alpha_k * self.remaining_budget / prev_rem)

        dependence_mode = (
            AllocationDependenceMode.CONDITIONALLY_GAUSSIAN
            if history_dependent
            else AllocationDependenceMode.FIXED_NON_ADAPTIVE
        )
        record = {
            "step_id": step_id,
            "alpha_k": float(alpha_k),
            "remaining_budget_after": self.remaining_budget,
            "allocation_state": allocation_state,
            "residual_status": residual_status,
            "residual_variance_scale": residual_variance_scale,
            "distribution_guarantee": dependence_mode.value,
            "unconditional_independence_claimed": False if history_dependent else True,
            "experimental": True,
            "promotable": False,
            "bar_increment": BAR_INCREMENT,
        }
        self.allocations.append(record)
        return record


# ---------------------------------------------------------------------------
# DISC-R13: Enter-ChronoDAG (v1.1 corrected)
# ---------------------------------------------------------------------------


class ChronoRelation(str, Enum):
    COMPATIBLE = "COMPATIBLE"
    PRECEDES = "PRECEDES"
    DIRECT_EDGE = "DIRECT_EDGE"
    REACHABLE = "REACHABLE"
    INCOMPATIBLE = "INCOMPATIBLE"


def assess_chrono_dag(
    correlation_matrix: Sequence[Sequence[float]] | np.ndarray,
    *,
    labels: Sequence[str] | None = None,
    psd_tol: float = -1e-10,
    zero_corr_tol: float = 1e-10,
) -> dict[str, Any]:
    """Audit global vs triplewise PSD and linear-correlation-only semantics for ChronoDAG (DISC-R13)."""
    R = np.asarray(correlation_matrix, dtype=float)
    if R.ndim != 2 or R.shape[0] != R.shape[1] or R.shape[0] < 2:
        raise ValueError("correlation_matrix must be a square 2D matrix of dimension >= 2.")
    if not np.all(np.isfinite(R)):
        raise ValueError("correlation_matrix must contain only finite entries.")

    dim = R.shape[0]
    sym = 0.5 * (R + R.T)
    global_eigs = np.linalg.eigvalsh(sym)
    global_min_eig = float(global_eigs[0])
    global_psd = bool(global_min_eig >= psd_tol)

    # Check all 3x3 principal submatrices when dim >= 3
    triplewise_psd = True
    min_triple_eig: float | None = None
    if dim >= 3:
        min_t = float("inf")
        for i in range(dim):
            for j in range(i + 1, dim):
                for k in range(j + 1, dim):
                    sub = sym[np.ix_([i, j, k], [i, j, k])]
                    me = float(np.linalg.eigvalsh(sub)[0])
                    if me < min_t:
                        min_t = me
                    if me < psd_tol:
                        triplewise_psd = False
        min_triple_eig = min_t

    zero_pairs: list[dict[str, Any]] = []
    node_names = list(labels) if labels is not None else [f"X{i}" for i in range(dim)]
    for i in range(dim):
        for j in range(i + 1, dim):
            if abs(float(sym[i, j])) <= zero_corr_tol:
                zero_pairs.append({
                    "pair": [node_names[i], node_names[j]],
                    "interpretation": "ZERO_LINEAR_CORRELATION_ONLY",
                    "general_independence_established": False,
                })

    return {
        "algorithm": "Enter-ChronoDAG",
        "version": "1.1",
        "dimension": dim,
        "global_psd": global_psd,
        "global_min_eigenvalue": global_min_eig,
        "triplewise_psd": triplewise_psd,
        "triplewise_min_eigenvalue": min_triple_eig,
        "triplewise_psd_without_global_psd": bool(triplewise_psd and not global_psd),
        "zero_correlation_pairs": zero_pairs,
        "distinct_relation_vocab": [r.value for r in ChronoRelation],
        "p2_slope_universal_bound_imported": False,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# DISC-R14: Enter-MultiWidth A / B / C (v1.1 corrected)
# ---------------------------------------------------------------------------


def multiwidth_cancellation(
    t_w: float,
    t_2w: float,
    t_4w: float,
    *,
    alpha: float,
    smooth_scaling_applicable: bool = True,
) -> dict[str, Any]:
    """MultiWidth-A: Three-width cancellation Delta_3^(alpha) = T(4w) - (2^alpha + 1) T(2w) + 2^alpha T(w)."""
    for name, val in (("t_w", t_w), ("t_2w", t_2w), ("t_4w", t_4w), ("alpha", alpha)):
        if not np.isfinite(val):
            raise ValueError(f"{name} must be finite.")
    pow_a = float(2.0 ** alpha)
    delta_3 = float(t_4w - (pow_a + 1.0) * t_2w + pow_a * t_w)
    return {
        "algorithm": "Enter-MultiWidth-A",
        "alpha": float(alpha),
        "delta_3": delta_3,
        "smooth_scaling_applicable": bool(smooth_scaling_applicable),
        "cancellation_status": "COMPUTED" if smooth_scaling_applicable else "APPLICABILITY_NOT_ESTABLISHED",
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def multiwidth_spectral_gap(
    eigenvalues: Sequence[float],
    perturbation_norm: float,
    *,
    k: int = 1,
) -> dict[str, Any]:
    """MultiWidth-B: Spectral-gap perturbation check.

    Failure of ``||E||_2 < gamma_k / 2`` emits ``GAP_CONDITION_NOT_SATISFIED`` /
    ``STABILITY_UNRESOLVED``, never ``PROVEN_UNSTABLE``.
    """
    eigs = np.sort(np.asarray(eigenvalues, dtype=float))[::-1]
    if eigs.ndim != 1 or eigs.size < 2 or not np.all(np.isfinite(eigs)):
        raise ValueError("eigenvalues must be a finite 1D sequence of length >= 2.")
    if k < 1 or k >= eigs.size:
        raise ValueError(f"k must satisfy 1 <= k < len(eigenvalues), got k={k}.")
    if perturbation_norm < 0.0 or not np.isfinite(perturbation_norm):
        raise ValueError("perturbation_norm must be finite and non-negative.")

    gamma_k = float(eigs[k - 1] - eigs[k])
    condition_met = bool(perturbation_norm < 0.5 * gamma_k)
    return {
        "algorithm": "Enter-MultiWidth-B",
        "k": int(k),
        "spectral_gap_gamma_k": gamma_k,
        "perturbation_norm": float(perturbation_norm),
        "gap_condition_satisfied": condition_met,
        "status": "SUBSPACE_STABILITY_BOUNDED" if condition_met else "GAP_CONDITION_NOT_SATISFIED",
        "stability_assessment": "BOUNDED_WITHIN_DAVIS_KAHAN_SCOPE" if condition_met else "STABILITY_UNRESOLVED",
        "proven_unstable": False,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def multiwidth_convex_hull_dual(
    points: Sequence[Sequence[float]] | np.ndarray,
    target_point: Sequence[float] | np.ndarray,
    *,
    tol: float = 1e-8,
    max_iter: int = 500,
) -> dict[str, Any]:
    """MultiWidth-C: Convex-hull distance dual to K = conv(P).

    Handles ``x* in K`` cleanly via ``HULL_MEMBERSHIP_WITNESSED`` without dividing by
    zero norm, and keeps hull membership distinct from Pareto optimality.
    """
    P = np.asarray(points, dtype=float)
    x = np.asarray(target_point, dtype=float)
    if P.ndim != 2 or P.shape[0] == 0 or P.shape[1] == 0:
        raise ValueError("points must be a non-empty 2D array.")
    if x.ndim != 1 or x.shape[0] != P.shape[1]:
        raise ValueError("target_point dimension must match points column count.")
    if not (np.all(np.isfinite(P)) and np.all(np.isfinite(x))):
        raise ValueError("points and target_point must be finite.")

    # Frank-Wolfe projection of x onto conv(P)
    n_pts = P.shape[0]
    w = np.full(n_pts, 1.0 / n_pts, dtype=float)
    z = w @ P
    for _ in range(max_iter):
        grad = z - x
        # Minimize <grad, p_i> over i
        dots = P @ grad
        j = int(np.argmin(dots))
        d = P[j] - z
        denom = float(np.dot(d, d))
        if denom <= 1e-24:
            break
        step = float(np.clip(-np.dot(grad, d) / denom, 0.0, 1.0))
        if step <= 1e-15:
            break
        w = (1.0 - step) * w
        w[j] += step
        z = w @ P
        if float(np.linalg.norm(x - z)) <= tol:
            break

    diff = x - z
    dist = float(np.linalg.norm(diff))
    if dist <= tol:
        return {
            "algorithm": "Enter-MultiWidth-C",
            "status": "HULL_MEMBERSHIP_WITNESSED",
            "distance_to_hull": 0.0,
            "separating_normal": None,
            "convex_weights": [float(v) for v in w],
            "hull_membership_implies_pareto_optimality": False,
            "experimental": True,
            "promotable": False,
            "bar_increment": BAR_INCREMENT,
        }

    normal = diff / dist
    return {
        "algorithm": "Enter-MultiWidth-C",
        "status": "STRICTLY_SEPARATED_FROM_HULL",
        "distance_to_hull": dist,
        "separating_normal": [float(v) for v in normal],
        "convex_weights_closest_point": [float(v) for v in w],
        "hull_membership_implies_pareto_optimality": False,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }
