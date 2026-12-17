"""Linear observation-fibre identifiability and design-geometry diagnostics (ENTER-Observation / RESOLVE-R5)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from enter_core.observation.contracts import NullSpaceWitness


@dataclass(frozen=True)
class RankAssessment:
    n_rows: int
    n_cols: int
    numerical_rank: int
    full_column_rank: bool
    tolerance: float
    singular_values: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_rows": self.n_rows,
            "n_cols": self.n_cols,
            "numerical_rank": self.numerical_rank,
            "full_column_rank": self.full_column_rank,
            "tolerance": self.tolerance,
            "singular_values": list(self.singular_values),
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
) -> DesignGeometry:
    """Assess numerical rank, conditioning, and exact null-space basis of a linear design matrix X."""
    X = np.asarray(design_matrix, dtype=float)
    if X.ndim != 2 or X.shape[0] == 0 or X.shape[1] == 0:
        raise ValueError("design_matrix must be a non-empty 2D numeric array.")
    if not np.all(np.isfinite(X)):
        raise ValueError("design_matrix contains non-finite values; preserve missingness explicitly instead.")

    _, s, vt = np.linalg.svd(X, full_matrices=True)
    tol = float(rtol * max(X.shape) * (s[0] if s.size > 0 else 1.0))
    rank = int(np.sum(s > tol))
    full_col = rank == X.shape[1]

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
) -> dict[str, Any]:
    """Check whether linear functional g(beta) = c^T beta is invariant on ker(X), i.e. c^T v = 0 for all v in ker(X)."""
    geom = assess_design_geometry(design_matrix, rtol=rtol)
    c = np.asarray(contrast, dtype=float)
    if c.ndim != 1 or c.shape[0] != geom.rank.n_cols:
        raise ValueError("contrast must be a 1D vector matching design_matrix column count.")
    if not np.all(np.isfinite(c)):
        raise ValueError("contrast must contain only finite values.")

    violating: list[dict[str, Any]] = []
    for w in geom.null_space_basis:
        v = np.asarray(w.null_vector, dtype=float)
        ip = float(np.dot(c, v))
        if abs(ip) > max(1e-9, rtol * float(np.linalg.norm(c) + 1.0)):
            violating.append({
                "witness_id": w.witness_id,
                "null_vector": list(w.null_vector),
                "target_inner_product": ip,
            })

    estimable = len(violating) == 0
    return {
        "estimable": estimable,
        "status": "target_estimable" if estimable else "target_not_estimable",
        "full_column_rank": geom.rank.full_column_rank,
        "numerical_rank": geom.rank.numerical_rank,
        "n_cols": geom.rank.n_cols,
        "violating_null_witnesses": violating,
        "causal_identification_established": False,
    }
