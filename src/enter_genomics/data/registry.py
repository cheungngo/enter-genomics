"""Central versioned dataset registry and standardized empirical run outcomes (PLAN-013 / Section 6.1 & 6.3)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.contracts.guards import ScientificInvariantError


class RunOutcome(str, Enum):
    SUCCESS = "SUCCESS"
    SUCCESS_WITH_OPTIONAL_ABSTENTIONS = "SUCCESS_WITH_OPTIONAL_ABSTENTIONS"
    PARTIAL_EMPIRICAL_EXECUTION = "PARTIAL_EMPIRICAL_EXECUTION"
    FAILED_REQUIRED_INPUT = "FAILED_REQUIRED_INPUT"
    FAILED_INTEGRITY_VALIDATION = "FAILED_INTEGRITY_VALIDATION"
    FAILED_SCIENTIFIC_VALIDATION = "FAILED_SCIENTIFIC_VALIDATION"


@dataclass(frozen=True)
class DatasetDescriptor:
    """Versioned empirical dataset descriptor with provenance, design, and lineage metadata."""

    dataset_id: str
    provider: str
    modality: str
    specimen: str
    disease: str
    organism: str = "homo_sapiens"
    tissue: str = "unspecified"
    assay_platform: str = "unspecified"
    input_scale: str = "unspecified"
    genome_build: str = "GRCh38"
    repeated_measures: bool = False
    participant_field: str | None = None
    visit_field: str | None = None
    related_accessions: tuple[str, ...] = ()
    relationship: str = "independent"
    compression: str = "none"
    require_complete_stream: bool = True
    source_url: str = ""
    sha256: str = ""

    def __post_init__(self) -> None:
        if not self.dataset_id.strip() or not self.provider.strip() or not self.modality.strip():
            raise ScientificInvariantError("DATA-001", "DatasetDescriptor requires dataset_id, provider, and modality.")
        if not self.disease.strip():
            raise ScientificInvariantError("DATA-002", "DatasetDescriptor requires explicit disease provenance.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "provider": self.provider,
            "modality": self.modality,
            "specimen": self.specimen,
            "disease": self.disease,
            "organism": self.organism,
            "tissue": self.tissue,
            "assay_platform": self.assay_platform,
            "input_scale": self.input_scale,
            "genome_build": self.genome_build,
            "repeated_measures": self.repeated_measures,
            "participant_field": self.participant_field,
            "visit_field": self.visit_field,
            "related_accessions": list(self.related_accessions),
            "relationship": self.relationship,
            "compression": self.compression,
            "require_complete_stream": self.require_complete_stream,
            "source_url": self.source_url,
            "sha256": self.sha256,
        }


def classify_run_outcome(
    *,
    required_inputs_ok: bool,
    integrity_ok: bool,
    scientific_validation_ok: bool,
    required_analyses_completed: int,
    required_analyses_total: int,
    optional_abstentions: int = 0,
) -> RunOutcome:
    """Distinguish PIPELINE_COMPLETED from ALL_REQUIRED_EMPIRICAL_ANALYSES_COMPLETED (Section 6.3)."""
    if not required_inputs_ok:
        return RunOutcome.FAILED_REQUIRED_INPUT
    if not integrity_ok:
        return RunOutcome.FAILED_INTEGRITY_VALIDATION
    if not scientific_validation_ok:
        return RunOutcome.FAILED_SCIENTIFIC_VALIDATION
    if required_analyses_completed < required_analyses_total:
        return RunOutcome.PARTIAL_EMPIRICAL_EXECUTION
    if optional_abstentions > 0:
        return RunOutcome.SUCCESS_WITH_OPTIONAL_ABSTENTIONS
    return RunOutcome.SUCCESS
