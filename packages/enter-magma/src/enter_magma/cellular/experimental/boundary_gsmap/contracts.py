"""ATLAS-R1 spatial interpretation statuses and boundary-aware contracts."""
from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum


class SpatialInterpretationStatus(StrEnum):
    BOUNDARY_PROVENANCE_AVAILABLE = "BOUNDARY_PROVENANCE_AVAILABLE"
    BOUNDARY_PROVENANCE_UNKNOWN = "BOUNDARY_PROVENANCE_UNKNOWN"
    DIRECT_CROSS_BOUNDARY_MIXING = "DIRECT_CROSS_BOUNDARY_MIXING"
    INDIRECT_MIXING_NOT_ASSESSED = "INDIRECT_MIXING_NOT_ASSESSED"
    BOUNDARY_SENSITIVE_RESULT = "BOUNDARY_SENSITIVE_RESULT"
    GEOMETRY_SENSITIVE_RESULT = "GEOMETRY_SENSITIVE_RESULT"
    REGISTRATION_SENSITIVE_RESULT = "REGISTRATION_SENSITIVE_RESULT"
    COMPARTMENT_ATTRIBUTION_AMBIGUOUS = "COMPARTMENT_ATTRIBUTION_AMBIGUOUS"
    SPATIAL_RESOLUTION_LIMITED = "SPATIAL_RESOLUTION_LIMITED"
    SPATIAL_LOCALIZATION_INCONCLUSIVE = "SPATIAL_LOCALIZATION_INCONCLUSIVE"


@dataclass(frozen=True, slots=True)
class BoundaryMixingReport:
    n_observations: int
    per_observation_mixing: tuple[float, ...]
    n_direct_crossing: int
    max_mixing: float
    indirect_mixing_assessed: bool = False
    status: SpatialInterpretationStatus = SpatialInterpretationStatus.INDIRECT_MIXING_NOT_ASSESSED
    bar_increment: int = 0
