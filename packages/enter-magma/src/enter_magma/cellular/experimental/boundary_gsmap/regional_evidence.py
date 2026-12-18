"""ATLAS-R1 SpatialRegionEvidenceV1 separating combined p-value from regional mean-effect uncertainty."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SpatialRegionEvidenceV1:
    region_identity: str
    original_observation_count: int
    valid_observation_count: int
    unavailable_observation_count: int
    donor_count: int
    section_count: int
    combined_p_value: float | None
    combination_method: str
    regional_effect_summary: float | None
    regional_effect_uncertainty: float | None
    uncertainty_target: str
    calibration_status: str = "NOT_ASSESSED"
    bar_increment: int = 0
