"""Domain-independent observation fibre, projection, and resolution contracts (ENTER-Observation / RESOLVE-R5)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ResolutionStatus(str, Enum):
    STRICT_REFINEMENT = "strict_refinement"
    EQUIVALENT_RESOLUTION = "equivalent_resolution"
    INFORMATION_LOSS = "information_loss"
    ASSUMPTION_DRIVEN_REFINEMENT = "assumption_driven_refinement"
    INCOMPARABLE_MODELS = "incomparable_models"
    UNRESOLVED_REFINEMENT = "unresolved_refinement"
    INVALID_COMPARISON = "invalid_comparison"
    NOT_ASSESSED = "not_assessed"


@dataclass(frozen=True)
class ObservationDescriptor:
    observation_id: str
    representation_kind: str
    dimension: int | None = None
    domain_description: str = ""
    missingness_preserved: bool = True

    def __post_init__(self) -> None:
        if not self.observation_id.strip():
            raise ValueError("ObservationDescriptor.observation_id must be non-empty.")
        if self.dimension is not None and self.dimension < 0:
            raise ValueError("ObservationDescriptor.dimension must be non-negative.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "observation_id": self.observation_id,
            "representation_kind": self.representation_kind,
            "dimension": self.dimension,
            "domain_description": self.domain_description,
            "missingness_preserved": self.missingness_preserved,
        }


@dataclass(frozen=True)
class ProjectionDescriptor:
    projection_id: str
    coarse_observation_id: str
    fine_observation_id: str
    operator_description: str
    invertible: bool = False

    def __post_init__(self) -> None:
        if not self.projection_id.strip() or not self.coarse_observation_id.strip() or not self.fine_observation_id.strip():
            raise ValueError("ProjectionDescriptor requires non-empty projection, coarse, and fine IDs.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "projection_id": self.projection_id,
            "coarse_observation_id": self.coarse_observation_id,
            "fine_observation_id": self.fine_observation_id,
            "operator_description": self.operator_description,
            "invertible": self.invertible,
        }


@dataclass(frozen=True)
class ParameterSpaceDescriptor:
    space_id: str
    parameter_names: tuple[str, ...]
    constraints: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.space_id.strip() or not self.parameter_names:
            raise ValueError("ParameterSpaceDescriptor requires space_id and non-empty parameter_names.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "space_id": self.space_id,
            "parameter_names": list(self.parameter_names),
            "constraints": list(self.constraints),
        }


@dataclass(frozen=True)
class TargetFunctional:
    target_id: str
    description: str
    parameter_space_id: str

    def __post_init__(self) -> None:
        if not self.target_id.strip() or not self.parameter_space_id.strip():
            raise ValueError("TargetFunctional requires non-empty target_id and parameter_space_id.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "description": self.description,
            "parameter_space_id": self.parameter_space_id,
        }


@dataclass(frozen=True)
class ComparisonScope:
    scope_id: str
    target_id: str
    coarse_observation_id: str
    fine_observation_id: str
    discrepancy_definition: str
    common_parameter_space: bool = True

    def __post_init__(self) -> None:
        if not self.scope_id.strip() or not self.target_id.strip():
            raise ValueError("ComparisonScope requires non-empty scope_id and target_id.")
        if not self.discrepancy_definition.strip():
            raise ValueError("ComparisonScope requires an explicit discrepancy_definition.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "scope_id": self.scope_id,
            "target_id": self.target_id,
            "coarse_observation_id": self.coarse_observation_id,
            "fine_observation_id": self.fine_observation_id,
            "discrepancy_definition": self.discrepancy_definition,
            "common_parameter_space": self.common_parameter_space,
        }


@dataclass(frozen=True)
class AssumptionRecord:
    assumption_id: str
    statement: str
    verified: bool = False
    domain_scope: str = "model_conditional"

    def __post_init__(self) -> None:
        if not self.assumption_id.strip() or not self.statement.strip():
            raise ValueError("AssumptionRecord requires non-empty assumption_id and statement.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "assumption_id": self.assumption_id,
            "statement": self.statement,
            "verified": self.verified,
            "domain_scope": self.domain_scope,
        }


@dataclass(frozen=True)
class TransformationWitness:
    witness_id: str
    original_members: tuple[str, ...]
    derived_representation_id: str
    lossless: bool
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.witness_id.strip() or not self.original_members:
            raise ValueError("TransformationWitness must preserve non-empty original_members (RES-INV-005).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "original_members": list(self.original_members),
            "derived_representation_id": self.derived_representation_id,
            "lossless": self.lossless,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class NullSpaceWitness:
    witness_id: str
    null_vector: tuple[float, ...]
    residual_norm: float
    target_inner_product: float | None = None

    def __post_init__(self) -> None:
        if not self.witness_id.strip() or not self.null_vector:
            raise ValueError("NullSpaceWitness requires non-empty witness_id and null_vector.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "null_vector": list(self.null_vector),
            "residual_norm": self.residual_norm,
            "target_inner_product": self.target_inner_product,
        }


@dataclass(frozen=True)
class ProjectionLossWitness:
    witness_id: str
    projection_id: str
    distinct_fine_states: tuple[str, ...]
    identical_coarse_observation: str
    target_differs: bool

    def __post_init__(self) -> None:
        if len(set(self.distinct_fine_states)) < 2:
            raise ValueError("ProjectionLossWitness requires at least two distinct fine states.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "projection_id": self.projection_id,
            "distinct_fine_states": list(self.distinct_fine_states),
            "identical_coarse_observation": self.identical_coarse_observation,
            "target_differs": self.target_differs,
        }


@dataclass(frozen=True)
class SelectionHistory:
    history_id: str
    stages: tuple[str, ...]
    selected_family: str
    selection_event: str
    uncertainty_scope: str

    def __post_init__(self) -> None:
        if not self.history_id.strip() or not self.stages or not self.selection_event.strip():
            raise ValueError("SelectionHistory requires history_id, non-empty stages, and selection_event (RES-INV-008).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "history_id": self.history_id,
            "stages": list(self.stages),
            "selected_family": self.selected_family,
            "selection_event": self.selection_event,
            "uncertainty_scope": self.uncertainty_scope,
        }


@dataclass(frozen=True)
class TransferAssumption:
    transfer_id: str
    source_context: str
    target_context: str
    assumptions: tuple[str, ...]
    unconditional_hierarchy_claimed: bool = False

    def __post_init__(self) -> None:
        if self.unconditional_hierarchy_claimed:
            raise ValueError("Unconditional ancestry or context transfer hierarchy is prohibited (RES-INV-016).")
        if not self.assumptions:
            raise ValueError("Directional transfer claims must state explicit assumptions (RES-INV-017).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "transfer_id": self.transfer_id,
            "source_context": self.source_context,
            "target_context": self.target_context,
            "assumptions": list(self.assumptions),
            "unconditional_hierarchy_claimed": self.unconditional_hierarchy_claimed,
        }


@dataclass(frozen=True)
class ResolutionAssessment:
    target_id: str
    coarse_observation_id: str
    fine_observation_id: str
    status: ResolutionStatus
    assumptions: tuple[str, ...] = ()
    witness_ids: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    experimental: bool = True

    def __post_init__(self) -> None:
        if not self.target_id.strip():
            raise ValueError("A resolution assessment requires a target.")
        if not self.coarse_observation_id.strip():
            raise ValueError("A coarse observation identity is required.")
        if not self.fine_observation_id.strip():
            raise ValueError("A fine observation identity is required.")
        if self.status in {
            ResolutionStatus.STRICT_REFINEMENT,
            ResolutionStatus.EQUIVALENT_RESOLUTION,
            ResolutionStatus.INFORMATION_LOSS,
        } and not self.witness_ids:
            raise ValueError("A definitive resolution claim requires witnesses.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "coarse_observation_id": self.coarse_observation_id,
            "fine_observation_id": self.fine_observation_id,
            "status": self.status.value,
            "assumptions": list(self.assumptions),
            "witness_ids": list(self.witness_ids),
            "limitations": list(self.limitations),
            "experimental": self.experimental,
        }
