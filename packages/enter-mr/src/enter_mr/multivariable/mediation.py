"""MR-704: Two-step and multivariable mediation with unstable-denominator guard (ENT331)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from enter_mr.contracts.missingness import Lifted, MissingReason


@dataclass(frozen=True)
class MediationReport:
    indirect_effect: Lifted[float]
    indirect_se: Lifted[float]
    direct_effect: Lifted[float]
    total_effect: Lifted[float]
    proportion_mediated: Lifted[float]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "indirect_effect": self.indirect_effect.to_dict(),
            "indirect_se": self.indirect_se.to_dict(),
            "direct_effect": self.direct_effect.to_dict(),
            "total_effect": self.total_effect.to_dict(),
            "proportion_mediated": self.proportion_mediated.to_dict(),
            "warnings": list(self.warnings),
        }


def two_step_mediation(
    a_effect: float,
    a_se: float,
    b_effect: float,
    b_se: float,
    total_effect: float,
    total_se: float,
    *,
    min_total_z: float = 2.0,
) -> MediationReport:
    """Compute indirect = a * b, direct = total - indirect, guarding proportion mediated when total ~ 0 (ENT331)."""
    indirect = a_effect * b_effect
    # Delta / Sobel first-order variance
    indirect_se = math.sqrt((b_effect * a_se) ** 2 + (a_effect * b_se) ** 2)
    direct = total_effect - indirect
    warnings: list[str] = []

    if abs(total_effect) <= 1e-12 or (total_se > 0 and abs(total_effect / total_se) < min_total_z):
        warnings.append(
            "Total effect is close to zero or statistically unstable; proportion mediated is suppressed (ENT331)."
        )
        prop: Lifted[float] = Lifted.missing(
            MissingReason.UNIDENTIFIABLE_DIRECT_EFFECT,
            "Unstable total-effect denominator for proportion mediated.",
        )
    else:
        prop = Lifted.observed(indirect / total_effect)

    return MediationReport(
        indirect_effect=Lifted.observed(indirect),
        indirect_se=Lifted.observed(indirect_se),
        direct_effect=Lifted.observed(direct),
        total_effect=Lifted.observed(total_effect),
        proportion_mediated=prop,
        warnings=tuple(warnings),
    )
