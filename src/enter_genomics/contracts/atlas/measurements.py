"""ATLAS-R5 modality-specific measurement contracts and donor/atlas independence accounting."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class MeasurementModality(StrEnum):
    """Distinct single-cell and spatial measurement modalities (ATLAS-INV-005)."""

    RNA_COUNT = "RNA_COUNT"
    NUCLEAR_RNA_COUNT = "NUCLEAR_RNA_COUNT"
    METHYLATION_RATIO = "METHYLATION_RATIO"
    ACCESSIBILITY_COUNT = "ACCESSIBILITY_COUNT"
    TARGETED_SPATIAL_COUNT = "TARGETED_SPATIAL_COUNT"
    MODEL_DERIVED_EXPRESSION = "MODEL_DERIVED_EXPRESSION"
    OTHER_DECLARED_MEASUREMENT = "OTHER_DECLARED_MEASUREMENT"


@dataclass(frozen=True, slots=True)
class MeasurementDescriptor:
    """Assay-aware measurement descriptor preventing silent cross-modality substitution."""

    measurement_id: str
    modality: MeasurementModality
    assay_identity: str
    measurement_units: str
    coverage_semantics: str
    feature_universe_id: str
    preprocessing_identity: str
    is_directly_measured: bool = True

    def __post_init__(self) -> None:
        if not self.measurement_id.strip() or not self.assay_identity.strip():
            raise ValueError("measurement_id and assay_identity are required.")
        if self.modality == MeasurementModality.MODEL_DERIVED_EXPRESSION and self.is_directly_measured:
            raise ValueError(
                "ATLAS-INV-004 violation: MODEL_DERIVED_EXPRESSION cannot be marked as directly measured."
            )

    def check_comparable_with(self, other: MeasurementDescriptor) -> dict[str, Any]:
        same_modality = self.modality == other.modality
        same_units = self.measurement_units == other.measurement_units
        return {
            "comparable": same_modality and same_units,
            "same_modality": same_modality,
            "same_units": same_units,
            "reason": (
                "Compatible modality and units"
                if (same_modality and same_units)
                else f"Incompatible measurement semantics: {self.modality.value} ({self.measurement_units}) vs {other.modality.value} ({other.measurement_units})"
            ),
        }


@dataclass(frozen=True, slots=True)
class AtlasIndependenceAssessment:
    """Cross-package independence accounting separating observation counts from donors, atlases, and GWAS (ATLAS-INV-006/007/026)."""

    n_observations: int
    n_cells: int = 0
    n_spots: int = 0
    n_sections: int = 0
    n_slides: int = 0
    n_specimens: int = 0
    n_unique_donors: int = 0
    n_primary_atlases: int = 0
    n_primary_gwas: int = 0
    n_independent_gwas: int = 0
    n_analysis_methods: int = 1

    def __post_init__(self) -> None:
        for field_name in (
            "n_observations", "n_cells", "n_spots", "n_sections", "n_slides",
            "n_specimens", "n_unique_donors", "n_primary_atlases",
            "n_primary_gwas", "n_independent_gwas", "n_analysis_methods",
        ):
            val = getattr(self, field_name)
            if val < 0:
                raise ValueError(f"{field_name} must be non-negative, got {val}.")
        if self.n_independent_gwas > self.n_primary_gwas and self.n_primary_gwas > 0:
            raise ValueError("n_independent_gwas cannot exceed n_primary_gwas.")

    @property
    def independent_genetic_replication(self) -> str:
        return "ESTABLISHED" if self.n_independent_gwas >= 2 else "NOT_ESTABLISHED"

    @property
    def independent_atlas_replication(self) -> str:
        return "ESTABLISHED" if self.n_primary_atlases >= 2 and self.n_unique_donors >= 2 else "NOT_ESTABLISHED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_observations": self.n_observations,
            "n_cells": self.n_cells,
            "n_spots": self.n_spots,
            "n_sections": self.n_sections,
            "n_slides": self.n_slides,
            "n_specimens": self.n_specimens,
            "n_unique_donors": self.n_unique_donors,
            "n_primary_atlases": self.n_primary_atlases,
            "n_primary_gwas": self.n_primary_gwas,
            "n_independent_gwas": self.n_independent_gwas,
            "n_analysis_methods": self.n_analysis_methods,
            "independent_genetic_replication": self.independent_genetic_replication,
            "independent_atlas_replication": self.independent_atlas_replication,
        }
