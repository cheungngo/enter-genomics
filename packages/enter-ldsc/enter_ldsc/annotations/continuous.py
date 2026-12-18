"""Backward-compatible ContinuousAnnotationDefinition extending AnnotationDefinition."""
from __future__ import annotations
from dataclasses import dataclass
from enter_ldsc.annotations.representations import AnnotationRepresentationFamily


@dataclass(frozen=True, slots=True)
class ContinuousAnnotationDefinition:
    annotation_id: str
    representation_family: AnnotationRepresentationFamily
    target_functional: str
    transformation_identity: str
    normalization_convention: str
    regularity_bound: float | None = None
    baseline_model_id: str | None = None

    def __post_init__(self) -> None:
        if not self.annotation_id.strip() or not self.target_functional.strip():
            raise ValueError("annotation_id and target_functional are required.")
        if self.representation_family != AnnotationRepresentationFamily.BINARY_MEMBERSHIP:
            if not self.normalization_convention.strip():
                raise ValueError("Continuous annotations require an explicit normalization_convention.")
