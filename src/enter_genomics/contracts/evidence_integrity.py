"""ENTER-EVIDENCE & ENTER-VERIFY shared scientific integrity contracts (EG-702..718, EV-R1..R12).

All scientific guards use explicit runtime validation (never bare ``assert``)
so every invariant remains active under ``python -O`` (INV-012).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class ImplicationRelation(str, Enum):
    DOES_NOT_IMPLY = "DOES_NOT_IMPLY"
    IMPLIES_NOT = "IMPLIES_NOT"
    ENTAILS_UNDER_ASSUMPTIONS = "ENTAILS_UNDER_ASSUMPTIONS"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class CounterexampleWitness:
    """Typed witness distinguishing DOES_NOT_IMPLY from IMPLIES_NOT (ENTER-WITNESS / EG-702)."""

    witness_id: str
    premise: str
    conclusion: str
    relation: ImplicationRelation
    witness_construction: str
    proves_negation: bool = False
    experimental: bool = True
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0 (INV-001).")
        if self.relation is ImplicationRelation.DOES_NOT_IMPLY and self.proves_negation:
            raise ValueError(
                "A DOES_NOT_IMPLY counterexample witness cannot claim proves_negation=True "
                "(DOES_NOT_IMPLY != IMPLIES_NOT, EG-702)."
            )
        if not self.witness_id.strip() or not self.witness_construction.strip():
            raise ValueError("CounterexampleWitness requires non-empty witness_id and witness_construction.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "premise": self.premise,
            "conclusion": self.conclusion,
            "relation": self.relation.value,
            "witness_construction": self.witness_construction,
            "proves_negation": self.proves_negation,
            "experimental": self.experimental,
            "bar_increment": self.bar_increment,
        }


class ConditionClosureState(str, Enum):
    CLOSED = "CLOSED"
    UNCLOSED = "UNCLOSED"
    ASSUMED = "ASSUMED"
    VIOLATED = "VIOLATED"
    NOT_ASSESSED = "NOT_ASSESSED"


@dataclass(frozen=True)
class IdentificationCondition:
    """Explicit identification gate condition (Identifiability-Gate-MR / EG-703)."""

    condition_id: str
    description: str
    state: ConditionClosureState
    evidence_ref: str | None = None

    def __post_init__(self) -> None:
        if self.state is ConditionClosureState.CLOSED and not (self.evidence_ref and self.evidence_ref.strip()):
            raise ValueError("A CLOSED IdentificationCondition requires a non-empty evidence_ref (EG-703).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "condition_id": self.condition_id,
            "description": self.description,
            "state": self.state.value,
            "evidence_ref": self.evidence_ref,
        }


class ThreeWayDecision(str, Enum):
    SUPPORTED_WITHIN_SCOPE = "SUPPORTED_WITHIN_SCOPE"
    CONTRADICTED_WITHIN_SCOPE = "CONTRADICTED_WITHIN_SCOPE"
    UNRESOLVED = "UNRESOLVED"


class OperationalStatus(str, Enum):
    EXECUTED = "EXECUTED"
    ABSTAINED = "ABSTAINED"
    NOT_RUN = "NOT_RUN"
    INVALID_INPUT = "INVALID_INPUT"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class CertifiedDecisionRecord:
    """Three-way epistemic decision strictly separated from operational execution status (ENTER-Cert / EG-709)."""

    record_id: str
    scope: str
    decision: ThreeWayDecision
    operational_status: OperationalStatus
    conditions: tuple[IdentificationCondition, ...] = ()
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0 (INV-001).")
        if self.experimental and self.promotable:
            raise ValueError("Experimental decision records cannot be promotable (ADR-005).")
        if self.operational_status is not OperationalStatus.EXECUTED and self.decision is not ThreeWayDecision.UNRESOLVED:
            raise ValueError(
                "Non-executed operational status cannot emit SUPPORTED_WITHIN_SCOPE or CONTRADICTED_WITHIN_SCOPE (EG-709)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "scope": self.scope,
            "decision": self.decision.value,
            "operational_status": self.operational_status.value,
            "conditions": [c.to_dict() for c in self.conditions],
            "experimental": self.experimental,
            "promotable": self.promotable,
            "bar_increment": self.bar_increment,
        }


class AnnotationProvenanceKind(str, Enum):
    EXTERNALLY_SUPPLIED = "EXTERNALLY_SUPPLIED"
    FITTED_ON_SAME_DATA = "FITTED_ON_SAME_DATA"
    PARTIALLY_FITTED = "PARTIALLY_FITTED"
    UNKNOWN_PROVENANCE = "UNKNOWN_PROVENANCE"


@dataclass(frozen=True)
class AnnotationProvenance:
    """Tracks whether annotations/weights/priors were externally supplied vs fitted on outcome data (ENTER-SUPPLY-CERT / EG-707)."""

    artifact_id: str
    provenance_kind: AnnotationProvenanceKind
    source_dataset_id: str | None = None
    outcome_dataset_id: str | None = None
    independent_of_outcome: bool = False

    def __post_init__(self) -> None:
        if self.provenance_kind in {
            AnnotationProvenanceKind.FITTED_ON_SAME_DATA,
            AnnotationProvenanceKind.PARTIALLY_FITTED,
            AnnotationProvenanceKind.UNKNOWN_PROVENANCE,
        } and self.independent_of_outcome:
            raise ValueError(
                f"AnnotationProvenance with kind={self.provenance_kind.value} cannot claim independent_of_outcome=True (EG-707)."
            )
        if (
            self.source_dataset_id
            and self.outcome_dataset_id
            and self.source_dataset_id == self.outcome_dataset_id
            and self.provenance_kind is AnnotationProvenanceKind.EXTERNALLY_SUPPLIED
        ):
            raise ValueError(
                "Annotation sourced from the same dataset as the outcome cannot be labeled EXTERNALLY_SUPPLIED (EG-707)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "provenance_kind": self.provenance_kind.value,
            "source_dataset_id": self.source_dataset_id,
            "outcome_dataset_id": self.outcome_dataset_id,
            "independent_of_outcome": self.independent_of_outcome,
        }


class SelectionUniquenessState(str, Enum):
    UNIQUE_UNDER_RULE = "UNIQUE_UNDER_RULE"
    NON_UNIQUE_TIE = "NON_UNIQUE_TIE"
    RULE_SENSITIVE = "RULE_SENSITIVE"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class SelectionRule:
    """Explicit selection rule declaring non-uniqueness when ties or rule sensitivity occur (EG-714)."""

    rule_id: str
    criterion: str
    selected_candidates: tuple[str, ...]
    uniqueness_state: SelectionUniquenessState
    forced_arbitrary_tie_break: bool = False

    def __post_init__(self) -> None:
        if len(self.selected_candidates) > 1 and self.uniqueness_state is SelectionUniquenessState.UNIQUE_UNDER_RULE:
            raise ValueError("Multiple selected candidates cannot be labeled UNIQUE_UNDER_RULE (EG-714).")
        if self.forced_arbitrary_tie_break and self.uniqueness_state is SelectionUniquenessState.UNIQUE_UNDER_RULE:
            raise ValueError("Arbitrary tie-breaking cannot certify UNIQUE_UNDER_RULE (EG-714).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "criterion": self.criterion,
            "selected_candidates": list(self.selected_candidates),
            "uniqueness_state": self.uniqueness_state.value,
            "forced_arbitrary_tie_break": self.forced_arbitrary_tie_break,
        }


@dataclass(frozen=True)
class HeraldedAssessment:
    """Three-axis heralded assessment separating availability, resolution, and quality (EG-708)."""

    entity_id: str
    availability: str
    resolution: str
    quality: str
    experimental: bool = True
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0 (INV-001).")
        for field_name, val in (
            ("availability", self.availability),
            ("resolution", self.resolution),
            ("quality", self.quality),
        ):
            if not str(val).strip():
                raise ValueError(f"HeraldedAssessment requires non-empty {field_name} axis (EG-708).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "availability": self.availability,
            "resolution": self.resolution,
            "quality": self.quality,
            "experimental": self.experimental,
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True)
class CompetingExplanationSet:
    """L4 competing explanations preserved without forcing a single winner (ENTER-CONSENSUS / EG-713)."""

    entity_id: str
    compatible_explanations: tuple[str, ...]
    eliminated_explanations: tuple[str, ...] = ()
    forced_single_winner: bool = False
    consensus_status: str = "MULTIPLE_COMPATIBLE_EXPLANATIONS"

    def __post_init__(self) -> None:
        if len(self.compatible_explanations) > 1 and self.forced_single_winner:
            raise ValueError(
                "CompetingExplanationSet cannot force a single winner when multiple explanations remain compatible (EG-713)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "compatible_explanations": list(self.compatible_explanations),
            "eliminated_explanations": list(self.eliminated_explanations),
            "forced_single_winner": self.forced_single_winner,
            "consensus_status": self.consensus_status,
        }


@dataclass(frozen=True)
class TargetRecoveryAssessment:
    """Separates target-functional recovery from full parameter-vector reconstruction (ENTER-RECOVERY / EG-711)."""

    target_id: str
    target_recoverable: bool
    full_parameter_recoverable: bool
    target_coverage_kappa: float | None
    relative_null_projection_rho: float | None
    note: str = ""

    def __post_init__(self) -> None:
        if self.full_parameter_recoverable and not self.target_recoverable:
            raise ValueError("Full parameter recovery implies target recovery; inconsistent flags (EG-711).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "target_recoverable": self.target_recoverable,
            "full_parameter_recoverable": self.full_parameter_recoverable,
            "target_coverage_kappa": self.target_coverage_kappa,
            "relative_null_projection_rho": self.relative_null_projection_rho,
            "note": self.note,
        }
