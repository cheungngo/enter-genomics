"""Annotation supply-versus-selection provenance certificate (EG-803)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class AnnotationOrigin(str, Enum):
    EXTERNALLY_SUPPLIED = "EXTERNALLY_SUPPLIED"
    INDEPENDENTLY_ESTIMATED = "INDEPENDENTLY_ESTIMATED"
    SELECTED_ON_DISCOVERY = "SELECTED_ON_DISCOVERY"
    SELECTED_ON_VALIDATION = "SELECTED_ON_VALIDATION"
    DERIVED_FROM_OTHER_ENGINE = "DERIVED_FROM_OTHER_ENGINE"
    REUSED_EVIDENCE = "REUSED_EVIDENCE"
    UNKNOWN_PROVENANCE = "UNKNOWN_PROVENANCE"


class CircularityStatus(str, Enum):
    NO_DETECTED_OVERLAP = "NO_DETECTED_OVERLAP"
    DISCOVERY_SELECTION_CIRCULARITY = "DISCOVERY_SELECTION_CIRCULARITY"
    VALIDATION_LEAKAGE = "VALIDATION_LEAKAGE"
    UNKNOWN_CIRCULARITY = "UNKNOWN_CIRCULARITY"


@dataclass(frozen=True)
class AnnotationSupplyCertificate:
    """Distinguishes externally supplied annotations from data-selected annotations (EG-803)."""

    annotation_id: str
    annotation_version: str
    origin: AnnotationOrigin
    source_dataset_ids: tuple[str, ...] = ()
    selection_dataset_ids: tuple[str, ...] = ()
    evaluation_dataset_ids: tuple[str, ...] = ()
    selection_policy_id: str = "UNSPECIFIED"
    selection_timestamp: str | None = None
    background_model: str = "UNSPECIFIED"
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")

    @property
    def selection_independence(self) -> str:
        if self.origin == AnnotationOrigin.UNKNOWN_PROVENANCE or not self.evaluation_dataset_ids:
            return "OPEN_PROVENANCE"
        overlap = set(self.selection_dataset_ids) & set(self.evaluation_dataset_ids)
        if overlap or self.origin in {AnnotationOrigin.SELECTED_ON_DISCOVERY, AnnotationOrigin.SELECTED_ON_VALIDATION, AnnotationOrigin.REUSED_EVIDENCE}:
            return "SELECTION_DEPENDENT"
        return "NO_DECLARED_EVALUATION_OVERLAP"

    @property
    def circularity_status(self) -> CircularityStatus:
        if self.origin == AnnotationOrigin.UNKNOWN_PROVENANCE:
            return CircularityStatus.UNKNOWN_CIRCULARITY
        if self.origin == AnnotationOrigin.SELECTED_ON_VALIDATION:
            return CircularityStatus.VALIDATION_LEAKAGE
        if set(self.selection_dataset_ids) & set(self.evaluation_dataset_ids):
            return CircularityStatus.DISCOVERY_SELECTION_CIRCULARITY
        if self.origin == AnnotationOrigin.SELECTED_ON_DISCOVERY:
            return CircularityStatus.DISCOVERY_SELECTION_CIRCULARITY
        return CircularityStatus.NO_DETECTED_OVERLAP

    @property
    def claim_ceiling(self) -> str:
        if self.circularity_status in {CircularityStatus.DISCOVERY_SELECTION_CIRCULARITY, CircularityStatus.VALIDATION_LEAKAGE}:
            return "EXPLORATORY_SELECTION_CONDITIONAL"
        if self.circularity_status == CircularityStatus.UNKNOWN_CIRCULARITY:
            return "OPEN_PROVENANCE_UNVALIDATED"
        return "MODEL_CONDITIONAL"

    def to_dict(self) -> dict[str, Any]:
        return {
            "annotation_id": self.annotation_id,
            "annotation_version": self.annotation_version,
            "coefficient_origin": self.origin.value,
            "source_dataset_ids": list(self.source_dataset_ids),
            "selection_dataset_ids": list(self.selection_dataset_ids),
            "evaluation_dataset_ids": list(self.evaluation_dataset_ids),
            "selection_policy_id": self.selection_policy_id,
            "selection_timestamp": self.selection_timestamp,
            "selection_independence": self.selection_independence,
            "circularity_status": self.circularity_status.value,
            "background_model": self.background_model,
            "claim_ceiling": self.claim_ceiling,
            "bar_increment": self.bar_increment,
        }
