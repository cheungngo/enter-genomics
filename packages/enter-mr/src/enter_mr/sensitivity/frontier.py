"""MR-304 & Section 18.2 (EPSF): Pleiotropy Sensitivity Frontier for bounded direct effects |alpha_j| <= delta_j.

Explicitly separated from statistical confidence intervals (ENT336).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class PleiotropySensitivityFrontier:
    """Deterministic compatibility set Theta(delta) = {theta : |Gamma_j - theta * gamma_j| <= delta_j}."""

    direct_effect_budget: float
    compatible_lower: float | None
    compatible_upper: float | None
    is_nonempty: bool
    effect_sign_identified: bool
    null_compatible: bool
    minimum_budget_for_null: float
    minimum_budget_for_sign_reversal: float
    is_confidence_set: bool = False

    def __post_init__(self) -> None:
        if self.is_confidence_set:
            raise ValueError("Direct-effect sensitivity set cannot be represented as a confidence set (ENT336).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "direct_effect_budget": self.direct_effect_budget,
            "compatible_effect_set": [self.compatible_lower, self.compatible_upper] if self.is_nonempty else [],
            "is_nonempty": self.is_nonempty,
            "effect_sign_identified": self.effect_sign_identified,
            "null_compatible": self.null_compatible,
            "minimum_budget_for_null": self.minimum_budget_for_null,
            "minimum_budget_for_sign_reversal": self.minimum_budget_for_sign_reversal,
            "is_confidence_set": False,
        }


def compute_pleiotropy_frontier(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    delta: float,
) -> PleiotropySensitivityFrontier:
    """Compute Theta(delta) = intersection_j [(Gamma_j - delta)/gamma_j, (Gamma_j + delta)/gamma_j] (MR-304)."""
    g = np.asarray(gamma, dtype=np.float64)
    G = np.asarray(Gamma, dtype=np.float64)
    if g.ndim != 1 or G.shape != g.shape or g.size == 0:
        raise ValueError("gamma and Gamma must be non-empty 1D arrays of equal length.")
    if delta < 0.0:
        raise ValueError("Direct-effect budget delta must be non-negative.")

    nonzero = np.abs(g) > 1e-15
    if not np.any(nonzero):
        return PleiotropySensitivityFrontier(
            direct_effect_budget=float(delta),
            compatible_lower=None,
            compatible_upper=None,
            is_nonempty=False,
            effect_sign_identified=False,
            null_compatible=bool(np.all(np.abs(G) <= delta)),
            minimum_budget_for_null=float(np.max(np.abs(G))),
            minimum_budget_for_sign_reversal=float(np.max(np.abs(G))),
        )

    lows: list[float] = []
    highs: list[float] = []
    for gj, Gj in zip(g[nonzero], G[nonzero]):
        a = (Gj - delta) / gj
        b = (Gj + delta) / gj
        lows.append(min(a, b))
        highs.append(max(a, b))

    lo = float(max(lows))
    hi = float(min(highs))
    nonempty = lo <= hi + 1e-12
    if nonempty and lo > hi:
        mid = 0.5 * (lo + hi)
        lo = hi = mid

    null_compat = bool(nonempty and (lo <= 0.0 <= hi))
    sign_id = bool(nonempty and ((lo > 0.0) or (hi < 0.0)))
    # Minimum uniform delta such that theta = 0 is compatible: max_j |Gamma_j|
    min_delta_null = float(np.max(np.abs(G)))

    return PleiotropySensitivityFrontier(
        direct_effect_budget=float(delta),
        compatible_lower=lo if nonempty else None,
        compatible_upper=hi if nonempty else None,
        is_nonempty=nonempty,
        effect_sign_identified=sign_id,
        null_compatible=null_compat,
        minimum_budget_for_null=min_delta_null,
        minimum_budget_for_sign_reversal=min_delta_null,
    )
