"""Shared domain-independent observation fibre and design-geometry contracts (RESOLVE-R5)."""

from enter_core.observation.contracts import (
    AssumptionRecord,
    ComparisonScope,
    NullSpaceWitness,
    ObservationDescriptor,
    ParameterSpaceDescriptor,
    ProjectionDescriptor,
    ProjectionLossWitness,
    ResolutionAssessment,
    ResolutionStatus,
    SelectionHistory,
    TargetFunctional,
    TransferAssumption,
    TransformationWitness,
)
from enter_core.observation.geometry import (
    ConditioningAssessment,
    DesignGeometry,
    RankAssessment,
    assess_design_geometry,
    assess_linear_target_estimability,
)

__all__ = [
    "AssumptionRecord",
    "ComparisonScope",
    "ConditioningAssessment",
    "DesignGeometry",
    "NullSpaceWitness",
    "ObservationDescriptor",
    "ParameterSpaceDescriptor",
    "ProjectionDescriptor",
    "ProjectionLossWitness",
    "RankAssessment",
    "ResolutionAssessment",
    "ResolutionStatus",
    "SelectionHistory",
    "TargetFunctional",
    "TransferAssumption",
    "TransformationWitness",
    "assess_design_geometry",
    "assess_linear_target_estimability",
]
