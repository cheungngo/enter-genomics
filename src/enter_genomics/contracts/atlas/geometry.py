"""ATLAS-R5 spatial geometry, coordinate frame, boundary, registration, and resource contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class SamplingGeometry(StrEnum):
    PLANAR_RECTANGULAR = "PLANAR_RECTANGULAR"
    PLANAR_HEXAGONAL = "PLANAR_HEXAGONAL"
    PLANAR_IRREGULAR = "PLANAR_IRREGULAR"
    REGISTERED_SECTIONS = "REGISTERED_SECTIONS"
    VOLUMETRIC = "VOLUMETRIC"
    UNKNOWN_GEOMETRY = "UNKNOWN_GEOMETRY"


class RegistrationStatus(StrEnum):
    COORDINATES_AVAILABLE = "COORDINATES_AVAILABLE"
    COMMON_FRAME_DECLARED = "COMMON_FRAME_DECLARED"
    REGISTRATION_DOCUMENTED = "REGISTRATION_DOCUMENTED"
    REGISTRATION_QUALITY_ASSESSED = "REGISTRATION_QUALITY_ASSESSED"
    REGISTRATION_UNCERTAINTY_AVAILABLE = "REGISTRATION_UNCERTAINTY_AVAILABLE"
    SECTION_COMPARABILITY_ESTABLISHED = "SECTION_COMPARABILITY_ESTABLISHED"
    SECTION_COMPARABILITY_INCONCLUSIVE = "SECTION_COMPARABILITY_INCONCLUSIVE"


class UncertaintyTarget(StrEnum):
    SPOT_ASSOCIATION = "SPOT_ASSOCIATION"
    REGION_COMBINED_PVALUE = "REGION_COMBINED_PVALUE"
    REGION_MEAN_EFFECT = "REGION_MEAN_EFFECT"
    REGION_MEAN_EFFECT_UNCERTAINTY = "REGION_MEAN_EFFECT_UNCERTAINTY"
    SPATIAL_DISPERSION = "SPATIAL_DISPERSION"
    SLIDE_LEVEL_VARIATION = "SLIDE_LEVEL_VARIATION"
    DONOR_LEVEL_VARIATION = "DONOR_LEVEL_VARIATION"


@dataclass(frozen=True, slots=True)
class CoordinateFrame:
    """Explicit spatial coordinate frame; physical units are never inferred from column count."""

    frame_id: str
    dimensionality: int
    coordinate_units: str
    sampling_geometry: SamplingGeometry = SamplingGeometry.UNKNOWN_GEOMETRY

    def __post_init__(self) -> None:
        if not self.frame_id.strip():
            raise ValueError("frame_id is required.")
        if self.dimensionality not in (2, 3):
            raise ValueError(f"CoordinateFrame dimensionality must be 2 or 3, got {self.dimensionality}.")
        if not self.coordinate_units.strip():
            raise ValueError("coordinate_units must be explicitly declared (never inferred).")

    def assert_compatible_with(self, other: CoordinateFrame) -> None:
        if self.frame_id != other.frame_id or self.coordinate_units != other.coordinate_units or self.dimensionality != other.dimensionality:
            raise ValueError(
                f"Incompatible CoordinateFrames: ({self.frame_id}, {self.dimensionality}D, {self.coordinate_units}) "
                f"vs ({other.frame_id}, {other.dimensionality}D, {other.coordinate_units})."
            )


@dataclass(frozen=True, slots=True)
class GeometryDescriptor:
    coordinate_frame: CoordinateFrame
    n_observations: int
    n_sections: int
    connected_components: int = 1
    resolution_description: str = "UNDECLARED"

    def __post_init__(self) -> None:
        if self.n_observations < 0 or self.n_sections < 0 or self.connected_components < 0:
            raise ValueError("Geometry counts must be non-negative.")


@dataclass(frozen=True, slots=True)
class BoundaryDescriptor:
    """Declared boundary provenance (ATLAS-INV-011 / ATLAS-INV-012)."""

    boundary_id: str
    provenance: str
    compartment_count: int
    boundary_uncertainty_available: bool = False
    indirect_mixing_assessed: bool = False

    def __post_init__(self) -> None:
        if not self.boundary_id.strip() or not self.provenance.strip():
            raise ValueError("boundary_id and provenance are required.")
        if self.compartment_count < 1:
            raise ValueError("compartment_count must be >= 1.")


@dataclass(frozen=True, slots=True)
class SectionRegistrationAssessment:
    """Honest cross-section registration metadata (ATLAS-INV-013)."""

    registration_method_identity: str
    source_coordinate_frame: str
    target_coordinate_frame: str
    section_order: tuple[str, ...]
    status: RegistrationStatus = RegistrationStatus.COORDINATES_AVAILABLE
    transform_provenance: str | None = None
    registration_uncertainty_available: bool = False
    unresolved_alignment: bool = True

    def __post_init__(self) -> None:
        if self.status == RegistrationStatus.SECTION_COMPARABILITY_ESTABLISHED:
            if not self.transform_provenance or not self.registration_uncertainty_available:
                raise ValueError(
                    "ATLAS-INV-013 violation: SECTION_COMPARABILITY_ESTABLISHED requires transform_provenance and registration_uncertainty_available."
                )


@dataclass(frozen=True, slots=True)
class SpatialDependenceDescriptor:
    spatial_dependence_present: bool
    marginal_calibration: str = "NOT_ASSESSED"
    joint_calibration: str = "NOT_ASSESSED"
    shared_gwas_across_spots: bool = True


@dataclass(frozen=True, slots=True)
class SpatialResourceEstimate:
    """Resource budget accounting returning RESOURCE_BUDGET_EXCEEDED rather than silent fallback."""

    observation_count: int
    feature_count: int
    sparse_storage_mb: float
    dense_storage_mb: float
    peak_memory_mb: float
    resource_budget_mb: float
    execution_backend: str = "sparse_knn"

    @property
    def status(self) -> str:
        return "WITHIN_BUDGET" if self.peak_memory_mb <= self.resource_budget_mb else "RESOURCE_BUDGET_EXCEEDED"

    def require_within_budget(self) -> None:
        if self.peak_memory_mb > self.resource_budget_mb:
            raise MemoryError(
                f"RESOURCE_BUDGET_EXCEEDED: peak_memory_mb={self.peak_memory_mb:.2f} > resource_budget_mb={self.resource_budget_mb:.2f}."
            )
