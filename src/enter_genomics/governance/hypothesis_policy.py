"""Declarative, versioned hypothesis adjudication policies and logical composition (PLAN-031 / Section 13.1-13.2).

Replaces ad-hoc Python ``adjudicate_*()`` conditionals with explicit, versioned
policies that enforce complete evidence for compound claims (ALL_OF / ANY_OF /
AT_LEAST_K / REQUIRES / CONTRADICTS / SENSITIVITY_REQUIRED / NOT_IDENTIFIABLE_FROM)
and separate orthogonal claim dimensions.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.version import BAR_INCREMENT


class LogicalOperator(str, Enum):
    ALL_OF = "ALL_OF"
    ANY_OF = "ANY_OF"
    AT_LEAST_K = "AT_LEAST_K"
    REQUIRES = "REQUIRES"
    CONTRADICTS = "CONTRADICTS"
    SENSITIVITY_REQUIRED = "SENSITIVITY_REQUIRED"
    NOT_IDENTIFIABLE_FROM = "NOT_IDENTIFIABLE_FROM"


class ComponentSupportState(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INCONCLUSIVE = "INCONCLUSIVE"
    MISSING = "MISSING"


@dataclass(frozen=True)
class HypothesisPolicy:
    """Declarative hypothesis adjudication specification."""

    hypothesis_id: str
    title: str
    estimand_kind: str
    primary_endpoint: str
    minimum_independent_cohorts: int = 1
    complete_panel_required: bool = True
    subject_dependence_accounted_for: bool = True
    frozen_preprocessing_required: bool = False
    decision_method: str = "prespecified_threshold"
    decision_margin: float | None = None
    confidence_level: float = 0.95
    claim_ceiling: str = "associative"
    required_missing_action: str = "abstain"
    clinical_promotion: bool = False
    required_sensitivities: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.hypothesis_id.strip() or not self.estimand_kind.strip():
            raise ScientificInvariantError("POL-001", "HypothesisPolicy requires non-empty hypothesis_id and estimand_kind.")
        if self.clinical_promotion:
            raise ScientificInvariantError(
                "POL-002",
                "Computational evidence policies cannot enable clinical_promotion=True (BAR_INCREMENT = 0).",
            )
        if not (0.5 < self.confidence_level < 1.0):
            raise ScientificInvariantError("POL-003", f"confidence_level must lie in (0.5, 1.0); got {self.confidence_level}.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "hypothesis_id": self.hypothesis_id,
            "title": self.title,
            "estimand_kind": self.estimand_kind,
            "primary_endpoint": self.primary_endpoint,
            "minimum_independent_cohorts": self.minimum_independent_cohorts,
            "complete_panel_required": self.complete_panel_required,
            "subject_dependence_accounted_for": self.subject_dependence_accounted_for,
            "frozen_preprocessing_required": self.frozen_preprocessing_required,
            "decision_method": self.decision_method,
            "decision_margin": self.decision_margin,
            "confidence_level": self.confidence_level,
            "claim_ceiling": self.claim_ceiling,
            "required_missing_action": self.required_missing_action,
            "clinical_promotion": self.clinical_promotion,
            "required_sensitivities": list(self.required_sensitivities),
        }


@dataclass(frozen=True)
class CompoundAdjudicationResult:
    """Orthogonal, non-conflated adjudication output for a compound scientific claim."""

    claim_id: str
    operator: LogicalOperator
    overall_state: str
    claim_ceiling: str
    satisfied_components: tuple[str, ...]
    unsatisfied_components: tuple[str, ...]
    missing_sensitivities: tuple[str, ...]
    clinical_evidence: str = "NOT_EVALUATED"
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "operator": self.operator.value,
            "overall_state": self.overall_state,
            "claim_ceiling": self.claim_ceiling,
            "satisfied_components": list(self.satisfied_components),
            "unsatisfied_components": list(self.unsatisfied_components),
            "missing_sensitivities": list(self.missing_sensitivities),
            "clinical_evidence": self.clinical_evidence,
            "bar_increment": self.bar_increment,
        }


def evaluate_compound_claim(
    claim_id: str,
    *,
    operator: LogicalOperator,
    component_states: Mapping[str, ComponentSupportState],
    required_sensitivities: Mapping[str, ComponentSupportState] | None = None,
    k: int = 1,
    claim_ceiling: str = "ASSOCIATIVE_WITHIN_SCOPE",
) -> CompoundAdjudicationResult:
    """Evaluate compound scientific claims without allowing partial support to pass ALL_OF."""
    if not component_states:
        raise ScientificInvariantError("POL-010", "evaluate_compound_claim requires at least one component.")

    satisfied = tuple(sorted(name for name, st in component_states.items() if st is ComponentSupportState.SUPPORTED))
    unsatisfied = tuple(sorted(name for name, st in component_states.items() if st is not ComponentSupportState.SUPPORTED))
    contradicted = [name for name, st in component_states.items() if st is ComponentSupportState.CONTRADICTED]

    missing_sens: list[str] = []
    if required_sensitivities:
        for sname, sst in required_sensitivities.items():
            if sst is not ComponentSupportState.SUPPORTED:
                missing_sens.append(sname)

    if missing_sens:
        overall = "INCOMPLETE_REQUIRED_SENSITIVITY"
    elif operator is LogicalOperator.NOT_IDENTIFIABLE_FROM:
        overall = "NOT_IDENTIFIABLE"
    elif operator is LogicalOperator.ALL_OF:
        if len(unsatisfied) == 0:
            overall = "FULLY_SUPPORTED"
        elif contradicted:
            overall = "CONTRADICTED"
        elif satisfied:
            overall = "PARTIALLY_SUPPORTED"
        else:
            overall = "UNSUPPORTED_OR_INCONCLUSIVE"
    elif operator is LogicalOperator.ANY_OF:
        overall = "SUPPORTED" if satisfied else ("CONTRADICTED" if contradicted else "UNSUPPORTED_OR_INCONCLUSIVE")
    elif operator is LogicalOperator.AT_LEAST_K:
        overall = "SUPPORTED" if len(satisfied) >= k else ("PARTIALLY_SUPPORTED" if satisfied else "UNSUPPORTED_OR_INCONCLUSIVE")
    elif operator is LogicalOperator.CONTRADICTS:
        overall = "CONTRADICTED" if contradicted else "NO_CONTRADICTION_OBSERVED"
    else:
        overall = "FULLY_SUPPORTED" if not unsatisfied else "PARTIALLY_SUPPORTED"

    return CompoundAdjudicationResult(
        claim_id=claim_id,
        operator=operator,
        overall_state=overall,
        claim_ceiling=claim_ceiling,
        satisfied_components=satisfied,
        unsatisfied_components=unsatisfied,
        missing_sensitivities=tuple(sorted(missing_sens)),
    )
