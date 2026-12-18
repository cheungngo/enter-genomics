"""ATLAS-R1 spatial averaging operator mixing assessment (L_i(W) in [0, 1])."""
from __future__ import annotations
from typing import Sequence
import numpy as np
from enter_magma.cellular.experimental.boundary_gsmap.contracts import (
    BoundaryMixingReport,
    SpatialInterpretationStatus,
)


def compute_cross_compartment_mixing(
    weight_matrix: np.ndarray,
    compartments: Sequence[str],
    *,
    tol: float = 1e-6,
) -> BoundaryMixingReport:
    """Compute descriptive direct cross-compartment mixing L_i(W) = sum_{j: C_j != C_i} W_ij.

    Enforces nonnegative row-stochastic weights (sum_j W_ij = 1). L_i(W) = 0 does not
    establish absence of indirect information transfer (ATLAS-INV-012).
    """
    W = np.asarray(weight_matrix, dtype=float)
    if W.ndim != 2 or W.shape[0] != W.shape[1]:
        raise ValueError("weight_matrix must be a square 2D array.")
    n = W.shape[0]
    if len(compartments) != n:
        raise ValueError("compartments length must match weight_matrix rows.")
    if np.any(W < -tol) or not np.all(np.isfinite(W)):
        raise ValueError("weight_matrix must be finite and nonnegative.")
    row_sums = W.sum(axis=1)
    if np.any(np.abs(row_sums - 1.0) > tol):
        raise ValueError("weight_matrix rows must sum to 1.0 (row-stochastic averaging operator).")

    mixing = []
    for i in range(n):
        c_i = compartments[i]
        val = float(sum(W[i, j] for j in range(n) if compartments[j] != c_i))
        mixing.append(max(0.0, min(1.0, val)))

    n_cross = sum(1 for v in mixing if v > tol)
    status = (
        SpatialInterpretationStatus.DIRECT_CROSS_BOUNDARY_MIXING
        if n_cross > 0
        else SpatialInterpretationStatus.INDIRECT_MIXING_NOT_ASSESSED
    )
    return BoundaryMixingReport(
        n_observations=n,
        per_observation_mixing=tuple(mixing),
        n_direct_crossing=n_cross,
        max_mixing=max(mixing) if mixing else 0.0,
        indirect_mixing_assessed=False,
        status=status,
        bar_increment=0,
    )
