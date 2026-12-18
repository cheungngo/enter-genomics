"""ATLAS-R5 three-way resolution calculus: representation vs observation vs identification resolution."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ResolutionDimensions:
    """Separates computational representation, assay observation, and statistical identification resolution."""

    representation_resolution: str
    observation_resolution: str
    identification_resolution: str
    physical_resolution: str = "UNDECLARED"
    segmentation_resolution: str = "UNDECLARED"
    genetic_localization_resolution: str = "UNDECLARED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "representation_resolution": self.representation_resolution,
            "observation_resolution": self.observation_resolution,
            "identification_resolution": self.identification_resolution,
            "physical_resolution": self.physical_resolution,
            "segmentation_resolution": self.segmentation_resolution,
            "genetic_localization_resolution": self.genetic_localization_resolution,
        }


@dataclass(frozen=True, slots=True)
class ComparisonScope:
    """Declares whether two atlas results share compatible coordinates, modalities, and target estimands."""

    comparable: bool
    coordinate_compatible: bool
    modality_compatible: bool
    estimator_compatible: bool
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class SpatialResolutionAssessment:
    """Partial-identification assessment preserving compatible explanations and resolution ceilings."""

    target_name: str
    dimensions: ResolutionDimensions
    identification_status: str
    compatible_explanations: tuple[str, ...]
    information_loss_present: bool
    claim_ceiling: str = "MODEL_CONDITIONAL_ASSOCIATION"

    def __post_init__(self) -> None:
        if len(self.compatible_explanations) > 1 and self.identification_status == "UNIQUE_UNDER_MODEL":
            raise ValueError(
                "ATLAS-INV-028 violation: non-unique compatible explanations cannot carry UNIQUE_UNDER_MODEL."
            )
