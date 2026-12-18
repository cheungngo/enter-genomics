"""ATLAS-R5 shared observation availability, descriptors, and transformation witnesses.

Extends MISS != 0.0 with its converse: OBSERVED_ZERO != MISS (ATLAS-INV-001..004).
All mandatory scientific guards raise ValueError and remain active under python -O.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from typing import Any

from enter_genomics.contracts.missingness import Lifted, MissingReason


class ObservationAvailability(StrEnum):
    """Typed observation availability states distinguishing observed zeros from unavailable records."""

    OBSERVED_ZERO = "OBSERVED_ZERO"
    OBSERVED_POSITIVE = "OBSERVED_POSITIVE"
    OBSERVED_VALUE = "OBSERVED_VALUE"
    NOT_ASSAYED = "NOT_ASSAYED"
    NO_COVERAGE = "NO_COVERAGE"
    FILTERED = "FILTERED"
    FAILED_MEASUREMENT = "FAILED_MEASUREMENT"
    MODEL_DERIVED = "MODEL_DERIVED"
    UNKNOWN = "UNKNOWN"


_UNAVAILABLE_STATES: frozenset[ObservationAvailability] = frozenset({
    ObservationAvailability.NOT_ASSAYED,
    ObservationAvailability.NO_COVERAGE,
    ObservationAvailability.FILTERED,
    ObservationAvailability.FAILED_MEASUREMENT,
    ObservationAvailability.UNKNOWN,
})


@dataclass(frozen=True, slots=True)
class ObservationRecord:
    """Single typed observation preserving observed zero vs missing vs model-derived semantics."""

    observation_id: str
    availability: ObservationAvailability
    value: float | None
    source_id: str
    reason: str | None = None

    def __post_init__(self) -> None:
        if not self.observation_id.strip():
            raise ValueError("Observation identity is required.")
        if not self.source_id.strip():
            raise ValueError("Observation provenance (source_id) is required.")

        if self.availability in _UNAVAILABLE_STATES:
            if self.value is not None:
                raise ValueError(
                    "ATLAS-INV-001 violation: unavailable observations cannot carry an invented numerical value."
                )
            if not self.reason or not self.reason.strip():
                raise ValueError("Unavailable observations require an explicit non-empty reason.")
            return

        if self.value is None or not isfinite(self.value):
            raise ValueError("Observed or model-derived records must carry a finite numerical value.")
        if self.availability == ObservationAvailability.OBSERVED_ZERO and self.value != 0.0:
            raise ValueError("OBSERVED_ZERO availability requires value == 0.0.")
        if self.availability == ObservationAvailability.OBSERVED_POSITIVE and self.value <= 0.0:
            raise ValueError("OBSERVED_POSITIVE availability requires value > 0.0.")

    @property
    def is_available(self) -> bool:
        return self.availability not in _UNAVAILABLE_STATES

    @property
    def is_directly_observed(self) -> bool:
        return self.availability in {
            ObservationAvailability.OBSERVED_ZERO,
            ObservationAvailability.OBSERVED_POSITIVE,
            ObservationAvailability.OBSERVED_VALUE,
        }

    def to_lifted(self) -> Lifted[float]:
        """Bridge cleanly into the existing ENTER-SIS Lifted algebra without inventing a second algebra."""
        if self.is_available and self.value is not None:
            return Lifted.observed(float(self.value))
        reason_map = {
            ObservationAvailability.NOT_ASSAYED: MissingReason.SOURCE_UNAVAILABLE,
            ObservationAvailability.NO_COVERAGE: MissingReason.INSUFFICIENT_COVERAGE,
            ObservationAvailability.FILTERED: MissingReason.INPUT_MISSING,
            ObservationAvailability.FAILED_MEASUREMENT: MissingReason.NUMERICAL_FAILURE,
            ObservationAvailability.UNKNOWN: MissingReason.INPUT_MISSING,
        }
        return Lifted.missing(
            reason_map.get(self.availability, MissingReason.INPUT_MISSING),
            detail=f"{self.availability.value}: {self.reason}",
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "observation_id": self.observation_id,
            "availability": self.availability.value,
            "value": self.value,
            "source_id": self.source_id,
            "reason": self.reason,
            "is_directly_observed": self.is_directly_observed,
        }


@dataclass(frozen=True, slots=True)
class FeatureUniverse:
    """Explicitly declared universe of eligible features for an assay or panel."""

    universe_id: str
    assay_identity: str
    feature_ids: tuple[str, ...]
    species: str = "Homo sapiens"

    def __post_init__(self) -> None:
        if not self.universe_id.strip():
            raise ValueError("universe_id is required.")
        if not self.feature_ids:
            raise ValueError("FeatureUniverse must contain at least one declared feature.")

    def contains(self, feature_id: str) -> bool:
        return feature_id in self.feature_ids


@dataclass(frozen=True, slots=True)
class ObservationDescriptor:
    """Metadata describing a recorded spatial or cellular observation unit."""

    observation_id: str
    specimen_id: str
    donor_id: str
    assay_identity: str
    observation_unit: str
    provenance_sha256: str = ""

    def __post_init__(self) -> None:
        if not self.observation_id.strip() or not self.donor_id.strip():
            raise ValueError("observation_id and donor_id are required.")


@dataclass(frozen=True, slots=True)
class TransformationWitness:
    """Explicit record of an original vs derived computational representation (ATLAS-INV-010)."""

    transformation_id: str
    operator_name: str
    input_representation: str
    output_representation: str
    preserves_original_ids: bool
    invertible: bool = False
    information_loss_assessed: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.transformation_id.strip() or not self.operator_name.strip():
            raise ValueError("transformation_id and operator_name are required.")
        if not self.preserves_original_ids:
            raise ValueError("ATLAS-INV-010 violation: transformations must preserve original observation identities.")
