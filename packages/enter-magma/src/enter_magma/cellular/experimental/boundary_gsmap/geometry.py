"""ATLAS-R1 directional geometry and coordinate-frame audit."""
from __future__ import annotations
from typing import Any
import numpy as np


def check_rigid_rotation_invariance(coords: np.ndarray, angle_rad: float) -> dict[str, Any]:
    """Verify pairwise Euclidean distance invariance under 2D rigid coordinate rotation (AT-B003)."""
    X = np.asarray(coords, dtype=float)
    if X.ndim != 2 or X.shape[1] != 2:
        raise ValueError("coords must be shape (n, 2).")
    c, s = float(np.cos(angle_rad)), float(np.sin(angle_rad))
    R = np.array([[c, -s], [s, c]], dtype=float)
    X_rot = X @ R.T
    d_orig = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=-1)
    d_rot = np.linalg.norm(X_rot[:, None, :] - X_rot[None, :, :], axis=-1)
    max_diff = float(np.max(np.abs(d_orig - d_rot))) if X.shape[0] else 0.0
    return {"max_pairwise_distance_diff": max_diff, "rotation_invariant": max_diff < 1e-10}
