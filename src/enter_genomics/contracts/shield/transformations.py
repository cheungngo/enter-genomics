"""ENTER-SHIELD Reference & Transfer Calculus transformation witnesses (Section 15)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class TransformationClass(str, Enum):
    EXACT_EQUIVALENCE = "EXACT_EQUIVALENCE"
    INVERTIBLE_REPRESENTATION_CHANGE = "INVERTIBLE_REPRESENTATION_CHANGE"
    INFORMATION_REDUCING = "INFORMATION_REDUCING"
    NUMERICAL_APPROXIMATION = "NUMERICAL_APPROXIMATION"
    MODEL_DEPENDENT_TRANSFER = "MODEL_DEPENDENT_TRANSFER"
    UNVERIFIED_TRANSFORMATION = "UNVERIFIED_TRANSFORMATION"


class SignedRepresentationStatus(str, Enum):
    SIGNED_PRESERVED = "SIGNED_PRESERVED"
    SIGNED_INFORMATION_LOST = "SIGNED_INFORMATION_LOST"
    SIGNED_REPRESENTATION_REQUIRED = "SIGNED_REPRESENTATION_REQUIRED"
    ORIENTATION_UNIDENTIFIED = "ORIENTATION_UNIDENTIFIED"


class TransformationWitnessError(ValueError):
    """Raised when a scientific transformation violates information-preservation rules."""


@dataclass(frozen=True, slots=True)
class ScientificTransformationWitness:
    transformation_id: str
    transformation_class: TransformationClass
    source_representation: str
    target_representation: str
    source_digest: str
    target_digest: str
    invertibility_status: str
    preserved_quantities: tuple[str, ...] = ()
    discarded_information: tuple[str, ...] = ()
    applicable_error_bound: float | None = None
    bound_assumptions: tuple[str, ...] = ()
    statistical_target_change: str = "UNCHANGED"
    scientific_claim_restriction: str = "CANNOT_EXCEED_SOURCE_CLAIM"
    claim_level_increased: bool = False
    execution_witness: str = ""
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if not self.transformation_id.strip():
            raise TransformationWitnessError("transformation_id is required.")
        if self.bar_increment != 0:
            raise TransformationWitnessError("BAR_INCREMENT must remain 0.")
        if self.transformation_class in {
            TransformationClass.INFORMATION_REDUCING,
            TransformationClass.NUMERICAL_APPROXIMATION,
            TransformationClass.MODEL_DEPENDENT_TRANSFER,
            TransformationClass.UNVERIFIED_TRANSFORMATION,
        } and self.claim_level_increased:
            raise TransformationWitnessError(
                f"Transformation class {self.transformation_class.value} cannot increase scientific identification claims without independent evidence."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/ScientificTransformationWitnessV1",
            "transformation_id": self.transformation_id,
            "transformation_class": self.transformation_class.value,
            "source_representation": self.source_representation,
            "target_representation": self.target_representation,
            "source_digest": self.source_digest,
            "target_digest": self.target_digest,
            "invertibility_status": self.invertibility_status,
            "preserved_quantities": list(self.preserved_quantities),
            "discarded_information": list(self.discarded_information),
            "applicable_error_bound": self.applicable_error_bound,
            "bound_assumptions": list(self.bound_assumptions),
            "statistical_target_change": self.statistical_target_change,
            "scientific_claim_restriction": self.scientific_claim_restriction,
            "claim_level_increased": self.claim_level_increased,
            "execution_witness": self.execution_witness,
            "bar_increment": self.bar_increment,
        }
