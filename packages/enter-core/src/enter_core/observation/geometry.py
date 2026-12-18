"""Linear observation-fibre identifiability and design-geometry diagnostics (ENTER-Observation / RESOLVE-R5 / EG-716).

Includes scale-invariant target estimability via the relative null-projection norm
``rho_c = ||P_{ker A} c||_2 / ||c||_2`` for ``c != 0``, explicit ``ZERO_TARGET`` and
``NUMERICAL_RANK_UNRESOLVED`` states, and target coverage
``kappa_c = ||P_{row(A)} c||_2^2 / ||c||_2^2`` satisfying ``kappa_c + rho_c^2 = 1``.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np

from enter_core.observation.contracts import NullSpaceWitness


class TargetEstimabilityState(str, Enum):
    TARGET_ESTIMABLE = "TARGET_ESTIMABLE"
    TARGET_NOT_ESTIMABLE = "TARGET_NOT_ESTIMABLE"
    ZERO_TARGET = "ZERO_TARGET"
    NUMERICAL_RANK_UNRESOLVED = "NUMERICAL_RANK_UNRESOLVED"


@dataclass(frozen=True)
class RankAssessment:
    n_rows: int
    n_cols: int
    numerical_rank: int
    full_column_rank: bool
    tolerance: float
    singular_values: tuple[float, ...]
    rank_boundary_ambiguous: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_rows": self.n_rows,
            "n_cols": self.n_cols,
            "numerical_rank": self.numerical_rank,
            "full_column_rank": self.full_column_rank,
            "tolerance": self.tolerance,
            "singular_values": list(self.singular_values),
            "rank_boundary_ambiguous": self.rank_boundary_ambiguous,
        }


@dataclass(frozen=True)
class ConditioningAssessment:
    condition_number: float | None
    near_collinear: bool
    collinearity_threshold: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "condition_number": self.condition_number,
            "near_collinear": self.near_collinear,
            "collinearity_threshold": self.collinearity_threshold,
        }


@dataclass(frozen=True)
class DesignGeometry:
    rank: RankAssessment
    conditioning: ConditioningAssessment
    null_space_basis: tuple[NullSpaceWitness, ...]
    causal_identification_established: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "rank": self.rank.to_dict(),
            "conditioning": self.conditioning.to_dict(),
            "null_space_basis": [w.to_dict() for w in self.null_space_basis],
            "causal_identification_established": self.causal_identification_established,
        }


def assess_design_geometry(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    *,
    rtol: float = 1e-10,
    collinearity_threshold: float = 1e3,
    ambiguity_factor: float = 10.0,
) -> DesignGeometry:
    """Assess numerical rank, conditioning, and exact null-space basis of a linear design matrix X."""
    X = np.asarray(design_matrix, dtype=float)
    if X.ndim != 2 or X.shape[0] == 0 or X.shape[1] == 0:
        raise ValueError("design_matrix must be a non-empty 2D numeric array.")
    if not np.all(np.isfinite(X)):
        raise ValueError("design_matrix contains non-finite values; preserve missingness explicitly instead.")

    _, s, vt = np.linalg.svd(X, full_matrices=True)
    s_max = float(s[0]) if s.size > 0 else 0.0
    tol = float(rtol * max(X.shape) * (s_max if s_max > 0.0 else 1.0))
    rank = int(np.sum(s > tol))
    full_col = rank == X.shape[1]

    # Detect singular values sitting right in the tolerance transition band [tol/f, tol*f]
    if s_max > 0.0 and ambiguity_factor > 1.0:
        band_low = tol / ambiguity_factor
        band_high = tol * ambiguity_factor
        rank_ambiguous = bool(np.any((s > band_low) & (s < band_high)))
    else:
        rank_ambiguous = False

    if rank == 0 or (s.size < X.shape[1]) or s[X.shape[1] - 1] <= tol:
        cond: float | None = None
        near_col = True
    else:
        cond = float(s[0] / s[X.shape[1] - 1])
        near_col = cond >= collinearity_threshold

    null_witnesses: list[NullSpaceWitness] = []
    for idx in range(rank, X.shape[1]):
        v = vt[idx]
        res_norm = float(np.linalg.norm(X @ v))
        null_witnesses.append(
            NullSpaceWitness(
                witness_id=f"NULL-BASIS-{idx - rank + 1}",
                null_vector=tuple(float(x) for x in v),
                residual_norm=res_norm,
            )
        )

    return DesignGeometry(
        rank=RankAssessment(
            n_rows=int(X.shape[0]),
            n_cols=int(X.shape[1]),
            numerical_rank=rank,
            full_column_rank=full_col,
            tolerance=tol,
            singular_values=tuple(float(x) for x in s),
            rank_boundary_ambiguous=rank_ambiguous,
        ),
        conditioning=ConditioningAssessment(
            condition_number=cond,
            near_collinear=near_col,
            collinearity_threshold=collinearity_threshold,
        ),
        null_space_basis=tuple(null_witnesses),
        causal_identification_established=False,
    )


def assess_linear_target_estimability(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    *,
    rtol: float = 1e-10,
    estimability_tol: float | None = None,
) -> dict[str, Any]:
    """Scale-invariant linear target estimability and coverage assessment (ENTER-COVERAGE / EG-716).

    For ``c != 0``, computes the exact relative null-projection norm
    ``rho_c = ||P_{ker A} c||_2 / ||c||_2`` and target coverage
    ``kappa_c = ||P_{row(A)} c||_2^2 / ||c||_2^2 = 1 - rho_c^2``.
    Scaling ``c`` by any nonzero scalar leaves ``rho_c``, ``kappa_c``, and the
    estimability decision invariant.
    """
    geom = assess_design_geometry(design_matrix, rtol=rtol)
    c = np.asarray(contrast, dtype=float)
    if c.ndim != 1 or c.shape[0] != geom.rank.n_cols:
        raise ValueError("contrast must be a 1D vector matching design_matrix column count.")
    if not np.all(np.isfinite(c)):
        raise ValueError("contrast must contain only finite values.")

    c_norm = float(np.linalg.norm(c))
    if c_norm == 0.0:
        return {
            "estimable": True,
            "status": "zero_target",
            "target_estimability_state": TargetEstimabilityState.ZERO_TARGET.value,
            "relative_null_projection_norm": 0.0,
            "target_coverage_kappa": None,
            "full_column_rank": geom.rank.full_column_rank,
            "numerical_rank": geom.rank.numerical_rank,
            "n_cols": geom.rank.n_cols,
            "violating_null_witnesses": [],
            "causal_identification_established": False,
        }

    rel_tol = float(estimability_tol if estimability_tol is not None else max(1e-9, rtol * 10.0))

    if geom.null_space_basis:
        v_null = np.stack([np.asarray(w.null_vector, dtype=float) for w in geom.null_space_basis], axis=0)
        coords = v_null @ c
        proj_null = v_null.T @ coords
        rho_c = float(min(1.0, max(0.0, np.linalg.norm(proj_null) / c_norm)))
    else:
        coords = np.zeros(0, dtype=float)
        rho_c = 0.0

    kappa_c = float(max(0.0, min(1.0, 1.0 - rho_c * rho_c)))

    violating: list[dict[str, Any]] = []
    for idx, w in enumerate(geom.null_space_basis):
        ip = float(coords[idx])
        rel_ip = abs(ip) / c_norm
        if rel_ip > rel_tol:
            violating.append({
                "witness_id": w.witness_id,
                "null_vector": list(w.null_vector),
                "target_inner_product": ip,
                "relative_inner_product": rel_ip,
            })

    if geom.rank.rank_boundary_ambiguous:
        state = TargetEstimabilityState.NUMERICAL_RANK_UNRESOLVED
        estimable = False
        legacy_status = "numerical_rank_unresolved"
    elif rho_c <= rel_tol:
        state = TargetEstimabilityState.TARGET_ESTIMABLE
        estimable = True
        legacy_status = "target_estimable"
    else:
        state = TargetEstimabilityState.TARGET_NOT_ESTIMABLE
        estimable = False
        legacy_status = "target_not_estimable"

    return {
        "estimable": estimable,
        "status": legacy_status,
        "target_estimability_state": state.value,
        "relative_null_projection_norm": rho_c,
        "target_coverage_kappa": kappa_c,
        "full_column_rank": geom.rank.full_column_rank,
        "numerical_rank": geom.rank.numerical_rank,
        "n_cols": geom.rank.n_cols,
        "violating_null_witnesses": violating,
        "causal_identification_established": False,
    }
