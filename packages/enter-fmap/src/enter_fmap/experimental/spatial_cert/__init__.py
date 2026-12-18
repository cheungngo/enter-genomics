"""FMAP-R6 / ATLAS-R4 Spatial-Cert: partial identification & spatial resolution assessment (ADR-005)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

IDENTITY = {
    "fmap_program_id": "FMAP-R6",
    "research_program": "ATLAS-R4",
    "display_name": "Spatial-Cert",
    "experimental": True,
    "promotable": False,
    "bar_increment": 0,
}


@dataclass(frozen=True, slots=True)
class SpatialCertAssessment:
    target_name: str
    representation_resolution: str
    observation_resolution: str
    identification_resolution: str
    compatible_explanations: tuple[str, ...]
    identification_status: str
    claim_ceiling: str = "MODEL_CONDITIONAL_ASSOCIATION"
    structural_completeness_certifies_biology: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if self.structural_completeness_certifies_biology:
            raise ValueError("Structural completeness cannot certify biological conclusions.")
        if len(self.compatible_explanations) > 1 and self.identification_status == "UNIQUE_UNDER_MODEL":
            raise ValueError("Non-unique compatible explanations cannot carry UNIQUE_UNDER_MODEL.")


def assess_spatial_resolution(
    target_name: str,
    *,
    representation_resolution: str,
    observation_resolution: str,
    compatible_explanations: tuple[str, ...],
) -> SpatialCertAssessment:
    if len(compatible_explanations) == 0:
        id_status = "UNRESOLVED"
        id_res = "UNAVAILABLE"
    elif len(compatible_explanations) == 1:
        id_status = "PARTIAL"
        id_res = observation_resolution
    else:
        id_status = "NON_UNIQUE"
        id_res = "AMBIGUOUS_MULTI_EXPLANATION"
    return SpatialCertAssessment(
        target_name=target_name,
        representation_resolution=representation_resolution,
        observation_resolution=observation_resolution,
        identification_resolution=id_res,
        compatible_explanations=compatible_explanations,
        identification_status=id_status,
        bar_increment=0,
    )
