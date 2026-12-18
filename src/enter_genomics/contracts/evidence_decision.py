"""Typed observation, evidence direction, validation, and digest semantics (EG-901, EG-904)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class ObservationStatus(str, Enum):
    OBSERVED = "OBSERVED"
    MISSING = "MISSING"
    PARTIAL = "PARTIAL"
    NOT_EVALUATED = "NOT_EVALUATED"


class EvidenceDirection(str, Enum):
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    INCONCLUSIVE = "INCONCLUSIVE"
    NOT_ASSESSED = "NOT_ASSESSED"


class ValidationStatus(str, Enum):
    VALIDATED_FOR_SCOPE = "VALIDATED_FOR_SCOPE"
    MODEL_CONDITIONAL = "MODEL_CONDITIONAL"
    UNVALIDATED = "UNVALIDATED"
    INVALID = "INVALID"


class DigestScope(str, Enum):
    FILE_BYTES = "FILE_BYTES"
    CANONICAL_DATA = "CANONICAL_DATA"
    CONFIGURATION = "CONFIGURATION"
    EXTERNAL_REFERENCE = "EXTERNAL_REFERENCE"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class TypedArtifactDigest:
    """Explicit separation of file-content identity from configuration identity (EG-904)."""

    artifact_id: str
    file_content_digest: str | None
    configuration_digest: str
    digest_scope: DigestScope
    canonical_data_digest: str | None = None
    reference_resource_digest: str | None = None

    @property
    def content_verified(self) -> bool:
        return self.file_content_digest is not None and self.digest_scope in {
            DigestScope.FILE_BYTES,
            DigestScope.CANONICAL_DATA,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "file_content_digest": self.file_content_digest,
            "canonical_data_digest": self.canonical_data_digest,
            "configuration_digest": self.configuration_digest,
            "reference_resource_digest": self.reference_resource_digest,
            "digest_scope": self.digest_scope.value,
            "content_verified": self.content_verified,
        }


@dataclass(frozen=True)
class EvidenceAxisDecision:
    """Three-dimensional evidence axis assessment: observation != support (EG-901)."""

    axis_name: str
    observation_status: ObservationStatus
    evidence_direction: EvidenceDirection
    validation_status: ValidationStatus
    policy_id: str = "ENTER-SIS-3.0-DEFAULT"
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")

    def to_axis_label(self, supported_label: str = "SUPPORTED_WITHIN_MODEL") -> str:
        """Compute conservative axis label from all three dimensions."""
        if self.observation_status in {ObservationStatus.NOT_EVALUATED, ObservationStatus.MISSING}:
            return "NOT_EVALUATED" if self.observation_status == ObservationStatus.NOT_EVALUATED else "UNOBSERVED_OR_ABSTAINED"
        if self.validation_status == ValidationStatus.INVALID:
            return "INVALID_DIAGNOSTIC"
        if self.evidence_direction == EvidenceDirection.CONTRADICTS:
            return "CONTRADICTED"
        if self.evidence_direction in {EvidenceDirection.INCONCLUSIVE, EvidenceDirection.NOT_ASSESSED}:
            return "OBSERVED_INCONCLUSIVE"
        if self.validation_status == ValidationStatus.UNVALIDATED:
            return "OBSERVED_UNVALIDATED"
        return supported_label

    def to_dict(self) -> dict[str, Any]:
        return {
            "axis_name": self.axis_name,
            "observation_status": self.observation_status.value,
            "evidence_direction": self.evidence_direction.value,
            "validation_status": self.validation_status.value,
            "policy_id": self.policy_id,
            "axis_label": self.to_axis_label(),
            "bar_increment": self.bar_increment,
        }
