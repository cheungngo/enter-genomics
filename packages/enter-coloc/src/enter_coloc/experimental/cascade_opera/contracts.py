"""Missingness-aware multi-layer compatibility contracts for Cascade-OPERA (RESOLVE-R2)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class LayerAvailabilityState(str, Enum):
    OBSERVED = "observed"
    OBSERVED_ZERO = "observed_zero"
    NOT_MEASURED = "not_measured"
    NOT_AVAILABLE = "not_available"
    NOT_APPLICABLE = "not_applicable"
    FILTERED = "filtered"
    FAILED_VALIDATION = "failed_validation"
    STRUCTURALLY_MISSING = "structurally_missing"
    UNKNOWN = "unknown"


class ConfigurationStatus(str, Enum):
    COMPLETE_CONFIGURATION = "complete_configuration"
    PARTIAL_CONFIGURATION = "partial_configuration"
    TRUNCATED_CONFIGURATION = "truncated_configuration"
    UNRESOLVED_CONFIGURATION = "unresolved_configuration"
    NON_UNIQUE_CLOSURE = "non_unique_closure"
    INVALID_CONFIGURATION = "invalid_configuration"
    NOT_ASSESSED = "not_assessed"


class CascadeCompatibilityStatus(str, Enum):
    SERIAL_COMPATIBLE = "serial_compatible"
    CONCURRENT_COMPATIBLE = "concurrent_compatible"
    MULTIPLE_STRUCTURES_COMPATIBLE = "multiple_structures_compatible"
    LINKAGE_NOT_EXCLUDED = "linkage_not_excluded"
    ORDERING_NOT_IDENTIFIED = "ordering_not_identified"
    INSUFFICIENT_LAYER_INFORMATION = "insufficient_layer_information"
    ASSUMPTION_DEPENDENT = "assumption_dependent"
    INCONCLUSIVE = "inconclusive"


PROHIBITED_PREMATURE_STATUSES = {
    "CERTIFIED_SERIAL_CASCADE",
    "CERTIFIED_CONCURRENT_PLEIOTROPY",
    "DIRECTED_CAUSAL_GRAPH_CERTIFIED",
}


@dataclass(frozen=True)
class LayerRecord:
    layer_id: str
    availability: LayerAvailabilityState
    observed_signal: bool | None = None
    exclusion_claimed: bool = False

    def __post_init__(self) -> None:
        if not self.layer_id.strip():
            raise ValueError("LayerRecord.layer_id must be non-empty.")
        missing_states = {
            LayerAvailabilityState.NOT_MEASURED,
            LayerAvailabilityState.NOT_AVAILABLE,
            LayerAvailabilityState.STRUCTURALLY_MISSING,
            LayerAvailabilityState.UNKNOWN,
            LayerAvailabilityState.FAILED_VALIDATION,
        }
        if self.availability in missing_states and self.exclusion_claimed:
            raise ValueError("Missing molecular layers cannot support exclusion (RES-INV-006 / MISS != 0.0).")
        if self.availability in missing_states and self.observed_signal is not None:
            raise ValueError("Unavailable layers must not encode observed_signal as True/False (preserve missingness).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "layer_id": self.layer_id,
            "availability": self.availability.value,
            "observed_signal": self.observed_signal,
            "exclusion_claimed": self.exclusion_claimed,
        }


@dataclass(frozen=True)
class MultiLayerEvidence:
    evidence_id: str
    layers: tuple[LayerRecord, ...]
    configuration_status: ConfigurationStatus
    compatibility_status: CascadeCompatibilityStatus
    compatible_explanations: tuple[str, ...]
    ordering_identified: bool = False
    heidi_non_rejection_treated_as_equivalence_proof: bool = False
    causal_certificate_issued: bool = False
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if not self.layers:
            raise ValueError("MultiLayerEvidence requires at least one LayerRecord.")
        if self.heidi_non_rejection_treated_as_equivalence_proof:
            raise ValueError("Statistical non-rejection is not proof of equivalence (RES-INV-011).")
        if self.causal_certificate_issued:
            raise ValueError("Multi-layer association compatibility cannot issue a causal certificate (RES-INV-010 / INV-007).")
        if len(self.compatible_explanations) > 1 and self.ordering_identified:
            raise ValueError("Multiple compatible structures cannot claim unique ordering_identified (RES-INV-012).")
        if self.promotable or self.bar_increment != 0:
            raise ValueError("Cascade-OPERA remains non-promotable with BAR_INCREMENT=0 (ADR-005).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "research_program_id": "RESOLVE-R2",
            "evidence_id": self.evidence_id,
            "layers": [lr.to_dict() for lr in self.layers],
            "configuration_status": self.configuration_status.value,
            "compatibility_status": self.compatibility_status.value,
            "compatible_explanations": list(self.compatible_explanations),
            "ordering_identified": self.ordering_identified,
            "causal_certificate_issued": self.causal_certificate_issued,
            "experimental": self.experimental,
            "promotable": self.promotable,
            "bar_increment": self.bar_increment,
        }
