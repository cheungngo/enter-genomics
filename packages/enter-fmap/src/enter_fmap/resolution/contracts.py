"""Resolution-Cert (FMAP-R5) contracts for coarse-vs-fine observation refinement."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ResolutionClass(str, Enum):
    STRICT_REFINEMENT = "strict_refinement"
    EQUIVALENT_RESOLUTION = "equivalent_resolution"
    INFORMATION_LOSS = "information_loss"
    INCOMPARABLE_MODELS = "incomparable_models"
    ASSUMPTION_DRIVEN_REFINEMENT = "assumption_driven_refinement"
    UNRESOLVED_REFINEMENT = "unresolved_refinement"
    INVALID_COMPARISON = "invalid_comparison"
    NOT_ASSESSED = "not_assessed"


class RefinementClassification(str, Enum):
    OBSERVATION_REFINEMENT_VERIFIED = "OBSERVATION_REFINEMENT_VERIFIED"
    ASSUMPTION_DRIVEN_REFINEMENT = "ASSUMPTION_DRIVEN_REFINEMENT"
    MODEL_CHANGE = "MODEL_CHANGE"
    INCOMPARABLE_TARGETS = "INCOMPARABLE_TARGETS"
    UNVERIFIED_REFINEMENT = "UNVERIFIED_REFINEMENT"
    EQUIVALENT_OBSERVATION = "EQUIVALENT_OBSERVATION"


@dataclass(frozen=True)
class ObservationRefinementWitness:
    """Structured witness for coarse-vs-fine observation refinement (replaces bare symbolic fallback strings)."""

    witness_id: str
    witness_kind: str
    refinement_classification: RefinementClassification
    projection_verified: bool
    assumptions_added: tuple[str, ...] = ()
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "witness_kind": self.witness_kind,
            "refinement_classification": self.refinement_classification.value,
            "projection_verified": self.projection_verified,
            "assumptions_added": list(self.assumptions_added),
            "detail": self.detail,
        }


@dataclass(frozen=True)
class ResolutionComparison:
    target_id: str
    coarse_observation_id: str
    fine_observation_id: str
    resolution_class: ResolutionClass
    coarse_identified_set: tuple[str, ...]
    fine_identified_set: tuple[str, ...]
    assumptions: tuple[str, ...] = ()
    witness_ids: tuple[str, ...] = ()
    refinement_witness: ObservationRefinementWitness | None = None
    limitations: tuple[str, ...] = ()
    experimental: bool = True

    def __post_init__(self) -> None:
        if not self.target_id.strip() or not self.coarse_observation_id.strip() or not self.fine_observation_id.strip():
            raise ValueError("ResolutionComparison requires target_id, coarse_observation_id, and fine_observation_id.")
        if self.resolution_class in {
            ResolutionClass.STRICT_REFINEMENT,
            ResolutionClass.EQUIVALENT_RESOLUTION,
            ResolutionClass.INFORMATION_LOSS,
        } and not self.witness_ids:
            raise ValueError("Definitive resolution classes require non-empty witness_ids.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "coarse_observation_id": self.coarse_observation_id,
            "fine_observation_id": self.fine_observation_id,
            "resolution_class": self.resolution_class.value,
            "coarse_identified_set": list(self.coarse_identified_set),
            "fine_identified_set": list(self.fine_identified_set),
            "assumptions": list(self.assumptions),
            "witness_ids": list(self.witness_ids),
            "refinement_witness": self.refinement_witness.to_dict() if self.refinement_witness is not None else None,
            "limitations": list(self.limitations),
            "experimental": self.experimental,
        }
