"""Resolution-aware and equivalence-preserving contracts for Fibre-isoTWAS (RESOLVE-R1)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class SupportEquivalenceKind(str, Enum):
    IDENTICAL_SUPPORT = "identical_support"
    IDENTICAL_COEFFICIENTS = "identical_coefficients"
    PROPORTIONAL_REPRESENTATION = "proportional_representation"
    IDENTICAL_OBSERVED_PREDICTIONS = "identical_observed_predictions"
    APPROXIMATE_SIMILARITY = "approximate_similarity"
    OBSERVATIONALLY_EQUIVALENT = "observationally_equivalent"
    NOT_ASSESSED = "not_assessed"


class IsoformResolutionStatus(str, Enum):
    COARSE_TARGET_IDENTIFIED = "coarse_target_identified"
    FINE_TARGET_IDENTIFIED_UNDER_MODEL = "fine_target_identified_under_model"
    FINE_TARGET_PARTIALLY_IDENTIFIED = "fine_target_partially_identified"
    AGGREGATION_INFORMATION_LOSS = "aggregation_information_loss"
    REPRESENTATION_REDUNDANCY = "representation_redundancy"
    MODEL_DEPENDENT_RESOLUTION = "model_dependent_resolution"
    RESOLUTION_INCONCLUSIVE = "resolution_inconclusive"
    NOT_ASSESSED = "not_assessed"


@dataclass(frozen=True)
class IsoformEquivalenceRecord:
    record_id: str
    gene_id: str
    original_isoform_ids: tuple[str, ...]
    equivalence_kind: SupportEquivalenceKind
    transitivity_assumed: bool = False
    unresolved_attribution: bool = True
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.original_isoform_ids:
            raise ValueError("IsoformEquivalenceRecord must preserve original_isoform_ids (RES-INV-005).")
        if self.equivalence_kind is SupportEquivalenceKind.APPROXIMATE_SIMILARITY and self.transitivity_assumed:
            raise ValueError("Approximate isoform similarity cannot assume transitivity (RES-INV-004).")
        if self.equivalence_kind is SupportEquivalenceKind.IDENTICAL_SUPPORT and not self.unresolved_attribution:
            raise ValueError("Shared predictor support alone does not resolve attribution (RES-INV-003).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "gene_id": self.gene_id,
            "original_isoform_ids": list(self.original_isoform_ids),
            "equivalence_kind": self.equivalence_kind.value,
            "transitivity_assumed": self.transitivity_assumed,
            "unresolved_attribution": self.unresolved_attribution,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class MultiplicityAssessment:
    selected_family: str
    selection_event: str
    error_criterion: str
    within_family_only: bool = True
    global_simultaneous_guarantee_claimed: bool = False
    assumptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.selected_family.strip() or not self.selection_event.strip():
            raise ValueError("MultiplicityAssessment requires selected_family and selection_event (RES-INV-008).")
        if self.within_family_only and self.global_simultaneous_guarantee_claimed:
            raise ValueError("Within-family error control cannot silently claim global simultaneous control (RES-INV-009).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "selected_family": self.selected_family,
            "selection_event": self.selection_event,
            "error_criterion": self.error_criterion,
            "within_family_only": self.within_family_only,
            "global_simultaneous_guarantee_claimed": self.global_simultaneous_guarantee_claimed,
            "assumptions": list(self.assumptions),
        }


@dataclass(frozen=True)
class FibreIsoTWASAssessment:
    gene_id: str
    coarse_observation_id: str
    fine_isoform_ids: tuple[str, ...]
    resolution_status: IsoformResolutionStatus
    predictor_representation_kind: str
    equivalence_records: tuple[IsoformEquivalenceRecord, ...] = ()
    multiplicity: MultiplicityAssessment | None = None
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if not self.fine_isoform_ids:
            raise ValueError("fine_isoform_ids must preserve original membership (RES-INV-005).")
        if self.predictor_representation_kind == "marginal_qtl_as_prediction_weights":
            raise ValueError("Prediction weights are not marginal QTL effects (RES-INV-007).")
        if self.promotable:
            raise ValueError("Experimental Fibre-isoTWAS outputs are non-promotable (ADR-005 / RES-INV-023).")
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "research_program_id": "RESOLVE-R1",
            "gene_id": self.gene_id,
            "coarse_observation_id": self.coarse_observation_id,
            "fine_isoform_ids": list(self.fine_isoform_ids),
            "resolution_status": self.resolution_status.value,
            "predictor_representation_kind": self.predictor_representation_kind,
            "equivalence_records": [r.to_dict() for r in self.equivalence_records],
            "multiplicity": self.multiplicity.to_dict() if self.multiplicity else None,
            "experimental": self.experimental,
            "promotable": self.promotable,
            "bar_increment": self.bar_increment,
        }
