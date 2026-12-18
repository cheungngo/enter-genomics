"""Shared ENTER-ATLAS (ATLAS-R5) observation, measurement, geometry, annotation, resolution, and evidence contracts."""

from enter_genomics.contracts.atlas.annotations import (
    AnnotationRepresentationFamily,
    AnnotationSupportVsMass,
    ContinuousAnnotationContract,
)
from enter_genomics.contracts.atlas.evidence import (
    PROHIBITED_PROMOTION_CLAIMS,
    VALID_ATLAS_PROGRAMS,
    validate_atlas_evidence_dict,
)
from enter_genomics.contracts.atlas.geometry import (
    BoundaryDescriptor,
    CoordinateFrame,
    GeometryDescriptor,
    RegistrationStatus,
    SamplingGeometry,
    SectionRegistrationAssessment,
    SpatialDependenceDescriptor,
    SpatialResourceEstimate,
    UncertaintyTarget,
)
from enter_genomics.contracts.atlas.measurements import (
    AtlasIndependenceAssessment,
    MeasurementDescriptor,
    MeasurementModality,
)
from enter_genomics.contracts.atlas.observations import (
    FeatureUniverse,
    ObservationAvailability,
    ObservationDescriptor,
    ObservationRecord,
    TransformationWitness,
)
from enter_genomics.contracts.atlas.resolution import (
    ComparisonScope,
    ResolutionDimensions,
    SpatialResolutionAssessment,
)

__all__ = [
    "AnnotationRepresentationFamily",
    "AnnotationSupportVsMass",
    "AtlasIndependenceAssessment",
    "BoundaryDescriptor",
    "ComparisonScope",
    "ContinuousAnnotationContract",
    "CoordinateFrame",
    "FeatureUniverse",
    "GeometryDescriptor",
    "MeasurementDescriptor",
    "MeasurementModality",
    "ObservationAvailability",
    "ObservationDescriptor",
    "ObservationRecord",
    "PROHIBITED_PROMOTION_CLAIMS",
    "RegistrationStatus",
    "ResolutionDimensions",
    "SamplingGeometry",
    "SectionRegistrationAssessment",
    "SpatialDependenceDescriptor",
    "SpatialResolutionAssessment",
    "SpatialResourceEstimate",
    "TransformationWitness",
    "UncertaintyTarget",
    "VALID_ATLAS_PROGRAMS",
    "validate_atlas_evidence_dict",
]
