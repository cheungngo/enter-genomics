"""SHIELD-R4 EdgeGate-SLALOM boundary-aware LD and summary-statistic preflight assessment (ADR-005 quarantined)."""

from enter_genomics.contracts.shield.preflight import (
    BoundaryApplicabilityAssessment,
    BoundaryApplicabilityStatus,
    CheckRecord,
    CheckState,
    PreflightEvidenceV1,
    QCDisposition,
    adjudicate_checks,
)
from enter_genomics.contracts.shield.transformations import (
    ScientificTransformationWitness,
    SignedRepresentationStatus,
    TransformationClass,
)

RESEARCH_ID = "SHIELD-R4"
EXPERIMENTAL = True
PROMOTABLE = False
from enter_core.types import BAR_INCREMENT

__all__ = [
    "BAR_INCREMENT",
    "BoundaryApplicabilityAssessment",
    "BoundaryApplicabilityStatus",
    "CheckRecord",
    "CheckState",
    "EXPERIMENTAL",
    "PROMOTABLE",
    "PreflightEvidenceV1",
    "QCDisposition",
    "RESEARCH_ID",
    "ScientificTransformationWitness",
    "SignedRepresentationStatus",
    "TransformationClass",
    "adjudicate_checks",
]
