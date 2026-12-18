"""Mendelian randomization open-conditions identification checklist (EG-802)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class ConditionStatus(str, Enum):
    PASSED_DIAGNOSTIC = "PASSED_DIAGNOSTIC"
    FAILED_DIAGNOSTIC = "FAILED_DIAGNOSTIC"
    ASSUMED = "ASSUMED"
    OPEN = "OPEN"
    CONTRADICTED = "CONTRADICTED"
    NOT_EVALUABLE = "NOT_EVALUABLE"
    NOT_APPLICABLE_WITH_REASON = "NOT_APPLICABLE_WITH_REASON"


@dataclass(frozen=True)
class MROpenConditionsChecklist:
    """Explicit 12-condition identification checklist accompanying every MR estimate (EG-802)."""

    method_id: str
    instrument_relevance: ConditionStatus = ConditionStatus.OPEN
    instrument_strength: ConditionStatus = ConditionStatus.OPEN
    independence_assumption: ConditionStatus = ConditionStatus.OPEN
    exclusion_restriction: ConditionStatus = ConditionStatus.OPEN
    horizontal_pleiotropy: ConditionStatus = ConditionStatus.OPEN
    ld_dependence: ConditionStatus = ConditionStatus.OPEN
    sample_overlap: ConditionStatus = ConditionStatus.OPEN
    allele_harmonization: ConditionStatus = ConditionStatus.OPEN
    population_compatibility: ConditionStatus = ConditionStatus.OPEN
    selection_bias: ConditionStatus = ConditionStatus.OPEN
    directionality: ConditionStatus = ConditionStatus.OPEN
    estimand_compatibility: ConditionStatus = ConditionStatus.OPEN
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")

    @property
    def conditions_map(self) -> dict[str, ConditionStatus]:
        return {
            "instrument_relevance": self.instrument_relevance,
            "instrument_strength": self.instrument_strength,
            "independence_assumption": self.independence_assumption,
            "exclusion_restriction": self.exclusion_restriction,
            "horizontal_pleiotropy": self.horizontal_pleiotropy,
            "ld_dependence": self.ld_dependence,
            "sample_overlap": self.sample_overlap,
            "allele_harmonization": self.allele_harmonization,
            "population_compatibility": self.population_compatibility,
            "selection_bias": self.selection_bias,
            "directionality": self.directionality,
            "estimand_compatibility": self.estimand_compatibility,
        }

    @property
    def open_conditions(self) -> tuple[str, ...]:
        return tuple(
            k for k, v in self.conditions_map.items()
            if v in {ConditionStatus.OPEN, ConditionStatus.ASSUMED, ConditionStatus.NOT_EVALUABLE}
        )

    @property
    def contradicted_or_failed(self) -> tuple[str, ...]:
        return tuple(
            k for k, v in self.conditions_map.items()
            if v in {ConditionStatus.FAILED_DIAGNOSTIC, ConditionStatus.CONTRADICTED}
        )

    @property
    def causal_identification_established(self) -> bool:
        """Causal identification is never established if exclusion/independence remain open or contradicted."""
        return len(self.open_conditions) == 0 and len(self.contradicted_or_failed) == 0

    @property
    def claim_ceiling(self) -> str:
        if self.contradicted_or_failed:
            return "NO_CAUSAL_CLAIM_DIAGNOSTIC_FAILED"
        if not self.causal_identification_established:
            return "MODEL_CONDITIONAL"
        return "CAUSAL_WITHIN_DECLARED_SCOPE"

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "identification": {k: v.value for k, v in self.conditions_map.items()},
            "open_conditions": list(self.open_conditions),
            "contradicted_or_failed": list(self.contradicted_or_failed),
            "causal_identification_established": self.causal_identification_established,
            "claim_ceiling": self.claim_ceiling,
            "bar_increment": self.bar_increment,
        }
