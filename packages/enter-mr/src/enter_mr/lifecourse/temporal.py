"""MR-1001, MR-1002, MR-1004 & Section 18.4 (ETIS): Lifecourse MVMR and Temporal Resolution Certificate."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from enter_mr.multivariable.mvmr import MVMRResult, mvmr_ivw
from enter_mr.numerical.linalg import svd_rank_diagnostics


@dataclass(frozen=True)
class TemporalIdentificationReport:
    """MR-1004 / ETIS: Certifies which temporal directions are actually genetically identified (MT-063, ENT325)."""

    observed_time_points: tuple[float, ...]
    trajectory_basis_dimension: int
    genetic_temporal_rank: int
    effective_temporal_rank: float
    singular_values: tuple[float, ...]
    weak_temporal_directions: int
    unresolved_time_windows: bool
    summary: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "observed_time_points": list(self.observed_time_points),
            "trajectory_basis_dimension": self.trajectory_basis_dimension,
            "genetic_temporal_rank": self.genetic_temporal_rank,
            "effective_temporal_rank": self.effective_temporal_rank,
            "singular_values": list(self.singular_values),
            "weak_temporal_directions": self.weak_temporal_directions,
            "unresolved_time_windows": self.unresolved_time_windows,
            "summary": self.summary,
        }


def audit_temporal_resolution(
    gamma_trajectories: np.ndarray,
    time_points: tuple[float, ...],
    *,
    relative_sv_threshold: float = 0.05,
) -> TemporalIdentificationReport:
    """Evaluate genetic temporal rank of instrument exposure trajectories gamma_j(t) (MR-1004, MT-063)."""
    G_t = np.asarray(gamma_trajectories, dtype=np.float64)
    if G_t.ndim != 2 or G_t.shape[1] != len(time_points):
        raise ValueError("gamma_trajectories must have shape (n_instruments, len(time_points)).")
    svd = svd_rank_diagnostics(G_t)
    s = svd["singular_values"]
    max_s = svd["largest_singular_value"]
    strong = int(np.sum(s >= relative_sv_threshold * max_s)) if max_s > 0 else 0
    weak = int(len(time_points) - strong)
    unresolved = strong < len(time_points)
    summary = (
        f"Observed {len(time_points)} time points; genetic temporal rank = {svd['numerical_rank']}, "
        f"strongly supported temporal directions = {strong}. "
        + (
            "Individual narrow time-window effects are not separately identified."
            if unresolved
            else "All temporal basis directions are numerically separated."
        )
    )
    return TemporalIdentificationReport(
        observed_time_points=tuple(float(t) for t in time_points),
        trajectory_basis_dimension=len(time_points),
        genetic_temporal_rank=svd["numerical_rank"],
        effective_temporal_rank=svd["effective_rank"],
        singular_values=tuple(float(v) for v in s),
        weak_temporal_directions=weak,
        unresolved_time_windows=unresolved,
        summary=summary,
    )


def discrete_time_lifecourse_mvmr(
    gamma_by_time: np.ndarray,
    se_gamma_by_time: np.ndarray,
    Gamma_outcome: np.ndarray,
    se_Gamma_outcome: np.ndarray,
    time_points: tuple[float, ...],
) -> tuple[MVMRResult, TemporalIdentificationReport]:
    """MR-1001: Discrete-time lifecourse MVMR paired with mandatory Temporal Resolution Certificate."""
    temp_report = audit_temporal_resolution(gamma_by_time, time_points)
    names = tuple(f"time_{t:g}" for t in time_points)
    mvmr_res = mvmr_ivw(gamma_by_time, se_gamma_by_time, Gamma_outcome, se_Gamma_outcome, exposure_names=names)
    return mvmr_res, temp_report
