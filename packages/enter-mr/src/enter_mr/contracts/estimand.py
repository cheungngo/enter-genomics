"""MR-001: Typed estimand registry preventing automatic pooling of incompatible estimands."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class EstimandKind(str, Enum):
    LINEAR_TOTAL_EFFECT = "linear_total_effect"
    CONDITIONAL_DIRECT_EFFECT = "conditional_direct_effect"
    LOCAL_AVERAGE_EFFECT = "local_average_effect"
    GENETIC_LIABILITY_EFFECT = "genetic_liability_effect"
    MOLECULAR_PROXY_EFFECT = "molecular_proxy_effect"
    TRAJECTORY_EFFECT = "trajectory_effect"
    TIME_WINDOW_EFFECT = "time_window_effect"
    WITHIN_FAMILY_EFFECT = "within_family_effect"
    INDIRECT_EFFECT = "indirect_effect"
    CONTROLLED_DIRECT_EFFECT = "controlled_direct_effect"


@dataclass(frozen=True)
class EstimandContract:
    exposure_id: str
    outcome_id: str
    estimand_kind: EstimandKind
    exposure_unit: str
    outcome_unit: str
    population_id: str
    time_horizon: str
    conditioning_set: tuple[str, ...] = ()
    intervention_interpretation: str = "genetic_association_proxy_not_intervention"
    assumptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.exposure_id or not self.outcome_id:
            raise ValueError("EstimandContract requires non-empty exposure_id and outcome_id (ENT302).")
        if not isinstance(self.estimand_kind, EstimandKind):
            raise TypeError(f"estimand_kind must be EstimandKind, got {type(self.estimand_kind).__name__}")
        if not self.exposure_unit or not self.outcome_unit:
            raise ValueError("EstimandContract requires explicit exposure_unit and outcome_unit.")

    def is_compatible_for_pooling(self, other: EstimandContract) -> bool:
        """Two estimands may only be pooled if their target contrast, units, population,
        time horizon, and conditioning set match identically."""
        return (
            self.exposure_id == other.exposure_id
            and self.outcome_id == other.outcome_id
            and self.estimand_kind == other.estimand_kind
            and self.exposure_unit == other.exposure_unit
            and self.outcome_unit == other.outcome_unit
            and self.population_id == other.population_id
            and self.time_horizon == other.time_horizon
            and tuple(sorted(self.conditioning_set)) == tuple(sorted(other.conditioning_set))
        )

    def require_compatible(self, other: EstimandContract) -> None:
        if not self.is_compatible_for_pooling(other):
            raise ValueError(
                f"Incompatible estimands cannot be pooled: "
                f"({self.estimand_kind.value}, {self.exposure_unit}, {self.outcome_unit}, "
                f"cond={self.conditioning_set}, pop={self.population_id}, horizon={self.time_horizon}) vs "
                f"({other.estimand_kind.value}, {other.exposure_unit}, {other.outcome_unit}, "
                f"cond={other.conditioning_set}, pop={other.population_id}, horizon={other.time_horizon})."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "exposure_id": self.exposure_id,
            "outcome_id": self.outcome_id,
            "estimand_kind": self.estimand_kind.value,
            "exposure_unit": self.exposure_unit,
            "outcome_unit": self.outcome_unit,
            "population_id": self.population_id,
            "time_horizon": self.time_horizon,
            "conditioning_set": list(self.conditioning_set),
            "intervention_interpretation": self.intervention_interpretation,
            "assumptions": list(self.assumptions),
        }
