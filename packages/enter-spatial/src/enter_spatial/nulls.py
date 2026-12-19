"""Competing Spatial Null Models & Empirical Resolution Reporting (Section 9.3)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

import numpy as np


class SpatialNullKind(str, Enum):
    RECTANGULAR_TOROIDAL_SHIFT = "RECTANGULAR_TOROIDAL_SHIFT"
    TISSUE_MASK_CONSTRAINED_DISPLACEMENT = "TISSUE_MASK_CONSTRAINED_DISPLACEMENT"
    LAYER_RESTRICTED_PERMUTATION = "LAYER_RESTRICTED_PERMUTATION"
    DENSITY_MATCHED_PERMUTATION = "DENSITY_MATCHED_PERMUTATION"
    DONOR_RESTRICTED_RESAMPLING = "DONOR_RESTRICTED_RESAMPLING"


PERMUTATION_BUDGETS: Mapping[str, int] = {
    "smoke": 99,
    "exploratory": 999,
    "principal": 4999,
    "high_resolution": 9999,
}


def minimum_empirical_p(n_permutations: int) -> float:
    """Exact empirical P-value resolution floor P_min = 1 / (B + 1)."""
    if n_permutations < 1:
        raise ValueError("n_permutations must be >= 1.")
    return float(1.0 / (n_permutations + 1))


@dataclass(frozen=True)
class SpatialNullResult:
    null_kind: SpatialNullKind
    observed_stat: float
    n_permutations: int
    p_value: float
    p_min_resolution: float
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "null_kind": self.null_kind.value,
            "observed_stat": self.observed_stat,
            "n_permutations": self.n_permutations,
            "p_value": self.p_value,
            "p_min_resolution": self.p_min_resolution,
            "bar_increment": self.bar_increment,
        }


def layer_restricted_permutation_test(
    values_a: Sequence[float],
    values_b: Sequence[float],
    layer_labels: Sequence[str],
    *,
    n_permutations: int = 999,
    seed: int = 20261218,
) -> SpatialNullResult:
    """Permute values_b strictly within anatomical cortical layers (avoids cross-layer toroidal artifacts)."""
    a = np.asarray(values_a, dtype=float)
    b = np.asarray(values_b, dtype=float)
    layers = np.asarray(layer_labels)
    if a.shape != b.shape or a.size != layers.size or a.size < 3:
        raise ValueError("values_a, values_b, and layer_labels must share length >= 3.")

    def _corr(x: np.ndarray, y: np.ndarray) -> float:
        sx, sy = float(np.std(x)), float(np.std(y))
        if sx <= 1e-12 or sy <= 1e-12:
            return 0.0
        return float(np.corrcoef(x, y)[0, 1])

    obs = _corr(a, b)
    rng = np.random.default_rng(seed)
    unique_layers = list(dict.fromkeys(layers.tolist()))
    layer_indices = [np.where(layers == lyr)[0] for lyr in unique_layers]

    exceed = 0
    for _ in range(n_permutations):
        b_perm = b.copy()
        for idx in layer_indices:
            if idx.size > 1:
                b_perm[idx] = b_perm[rng.permutation(idx)]
        if abs(_corr(a, b_perm)) >= abs(obs) - 1e-12:
            exceed += 1

    p_val = float((exceed + 1) / (n_permutations + 1))
    return SpatialNullResult(
        null_kind=SpatialNullKind.LAYER_RESTRICTED_PERMUTATION,
        observed_stat=obs,
        n_permutations=n_permutations,
        p_value=p_val,
        p_min_resolution=minimum_empirical_p(n_permutations),
        bar_increment=0,
    )
