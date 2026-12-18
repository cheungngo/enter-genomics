"""SHIELD-R4 EdgeGate-SLALOM seven-layer preflight and three-state adjudication contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class CheckState(str, Enum):
    PASS = "PASS"
    VERIFIED_DEFECT = "VERIFIED_DEFECT"
    UNRESOLVED = "UNRESOLVED"
    NOT_RUN = "NOT_RUN"


class QCDisposition(str, Enum):
    PASS_WITHIN_SCOPE = "PASS_WITHIN_SCOPE"
    EXCLUDED_DEFECT = "EXCLUDED_DEFECT"
    INCONCLUSIVE = "INCONCLUSIVE"


class BoundaryApplicabilityStatus(str, Enum):
    INTERIOR_CONTEXT_SUPPORTED = "INTERIOR_CONTEXT_SUPPORTED"
    BOUNDARY_CONTEXT_SUPPORTED = "BOUNDARY_CONTEXT_SUPPORTED"
    BOUNDARY_CONTEXT_INCOMPLETE = "BOUNDARY_CONTEXT_INCOMPLETE"
    EXTERNAL_DEPENDENCE_UNASSESSED = "EXTERNAL_DEPENDENCE_UNASSESSED"
    REFERENCE_COVERAGE_INCOMPLETE = "REFERENCE_COVERAGE_INCOMPLETE"
    PARTITION_SENSITIVE = "PARTITION_SENSITIVE"
    APPLICABILITY_UNRESOLVED = "APPLICABILITY_UNRESOLVED"


@dataclass(frozen=True, slots=True)
class CheckRecord:
    check_id: str
    state: CheckState
    layer: str = "Q0"
    witness_id: str | None = None
    reason: str = ""

    def __post_init__(self) -> None:
        if not self.check_id.strip():
            raise ValueError("Check identity is required.")
        if not isinstance(self.state, CheckState):
            raise TypeError("Invalid check state.")
        if self.state in {CheckState.PASS, CheckState.VERIFIED_DEFECT}:
            if not self.witness_id:
                raise ValueError("Conclusive checks require a witness.")
        if self.state != CheckState.PASS:
            if not self.reason.strip():
                raise ValueError("Non-passing checks require a reason.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "check_id": self.check_id,
            "layer": self.layer,
            "state": self.state.value,
            "witness_id": self.witness_id,
            "reason": self.reason,
        }


def adjudicate_checks(
    required: frozenset[str],
    records: tuple[CheckRecord, ...],
) -> QCDisposition:
    """Three-state adjudication (PASS_WITHIN_SCOPE / EXCLUDED_DEFECT / INCONCLUSIVE).

    Active under python -O (no bare assert statements).
    """
    if not required:
        raise ValueError("At least one mandatory check is required.")

    by_id = {r.check_id: r for r in records}
    if len(by_id) != len(records):
        raise ValueError("Duplicate check identity.")

    if any(
        by_id[key].state == CheckState.VERIFIED_DEFECT
        for key in required
        if key in by_id
    ):
        return QCDisposition.EXCLUDED_DEFECT

    if not required.issubset(by_id):
        return QCDisposition.INCONCLUSIVE

    if all(by_id[key].state == CheckState.PASS for key in required):
        return QCDisposition.PASS_WITHIN_SCOPE

    return QCDisposition.INCONCLUSIVE


@dataclass(frozen=True, slots=True)
class BoundaryApplicabilityAssessment:
    region_id: str
    partition_identity: str
    observation_scope: str
    required_context: tuple[str, ...]
    available_context: tuple[str, ...]
    boundary_membership: bool
    reference_coverage: float
    status: BoundaryApplicabilityStatus
    unresolved_context: tuple[str, ...] = ()
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/BoundaryApplicabilityAssessmentV1",
            "region_id": self.region_id,
            "partition_identity": self.partition_identity,
            "observation_scope": self.observation_scope,
            "required_context": list(self.required_context),
            "available_context": list(self.available_context),
            "boundary_membership": self.boundary_membership,
            "reference_coverage": self.reference_coverage,
            "status": self.status.value,
            "unresolved_context": list(self.unresolved_context),
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class PreflightEvidenceV1:
    target_id: str
    required_checks: frozenset[str]
    records: tuple[CheckRecord, ...]
    disposition: QCDisposition
    boundary_assessment: BoundaryApplicabilityAssessment | None = None
    alternative_explanations: tuple[str, ...] = ()
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0.")
        if self.experimental and self.promotable:
            raise ValueError("Experimental preflight evidence cannot be promotable (ADR-005).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/PreflightEvidenceV1",
            "research_id": "SHIELD-R4",
            "target_id": self.target_id,
            "required_checks": sorted(self.required_checks),
            "records": [r.to_dict() for r in self.records],
            "disposition": self.disposition.value,
            "boundary_assessment": self.boundary_assessment.to_dict() if self.boundary_assessment else None,
            "alternative_explanations": list(self.alternative_explanations),
            "governance": {
                "experimental": self.experimental,
                "promotable": self.promotable,
                "bar_increment": self.bar_increment,
            },
        }
