"""Result envelopes, implementation labels, execution witnesses, five ledgers, and experimental quarantine."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from enter_mr.contracts.assumptions import AssumptionLedger
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import ConfidenceSet, IdentificationStatus
from enter_mr.contracts.missingness import BAR_INCREMENT, Lifted


class ImplementationKind(str, Enum):
    OFFICIAL_BACKEND = "official_backend"
    NATIVE_REIMPLEMENTATION = "native_reimplementation"
    REFERENCE_EQUIVALENT = "reference_equivalent"
    NATIVE_EXTENSION = "native_extension"
    APPROXIMATION = "approximation"
    EXPERIMENTAL = "experimental"


class WitnessExecutionStatus(str, Enum):
    INSTALLED = "INSTALLED"
    VERSION_COMPATIBLE = "VERSION_COMPATIBLE"
    CAPABILITY_AVAILABLE = "CAPABILITY_AVAILABLE"
    DISPATCHED = "DISPATCHED"
    EXECUTED = "EXECUTED"
    VALIDATED = "VALIDATED"
    REFERENCE_COMPARED = "REFERENCE_COMPARED"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class ExecutionWitness:
    operation: str
    requested_backend: str
    resolved_backend: str
    execution_status: WitnessExecutionStatus
    fallback_used: bool
    input_digest: str
    output_digest: str
    reference_validation: str = "NOT_RUN"

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation": self.operation,
            "requested_backend": self.requested_backend,
            "resolved_backend": self.resolved_backend,
            "execution_status": self.execution_status.value,
            "fallback_used": self.fallback_used,
            "input_digest": self.input_digest,
            "output_digest": self.output_digest,
            "reference_validation": self.reference_validation,
        }


@dataclass(frozen=True)
class FiveLedgerRecord:
    """Section 29.2: Scientific separation of Measurement, Selection, Identification,
    Estimation, and Interpretation ledgers."""

    measurement: dict[str, Any] = field(default_factory=dict)
    selection: dict[str, Any] = field(default_factory=dict)
    identification: dict[str, Any] = field(default_factory=dict)
    estimation: dict[str, Any] = field(default_factory=dict)
    interpretation: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "measurement": self.measurement,
            "selection": self.selection,
            "identification": self.identification,
            "estimation": self.estimation,
            "interpretation": self.interpretation,
        }


@dataclass(frozen=True)
class MRResult:
    """Unified result envelope matching Section 24.4."""

    method_id: str
    implementation_kind: ImplementationKind
    estimand: EstimandContract
    effect: Lifted[float]
    standard_error: Lifted[float]
    p_value: Lifted[float]
    confidence_set: ConfidenceSet
    identification: IdentificationStatus
    assumptions: AssumptionLedger
    instrument_strength: dict[str, Any] = field(default_factory=dict)
    heterogeneity: dict[str, Any] = field(default_factory=dict)
    selection_history: dict[str, Any] = field(default_factory=dict)
    sensitivity: dict[str, Any] = field(default_factory=dict)
    reference_validation: dict[str, Any] = field(default_factory=lambda: {"status": "NOT_RUN"})
    execution_witness: ExecutionWitness | None = None
    claim_ceiling: str = "ASSOCIATION_ONLY"
    bar_increment: int = BAR_INCREMENT
    diagnostics: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("Standing invariant violated: BAR_INCREMENT must equal 0.")
        if self.identification in (
            IdentificationStatus.NOT_IDENTIFIED,
            IdentificationStatus.INSUFFICIENT_INFORMATION,
            IdentificationStatus.ASSUMPTION_CONFLICT,
        ) and self.claim_ceiling == "CAUSAL_COMPATIBLE_UNDER_ASSUMPTIONS":
            raise ValueError(
                "A p-value or point estimate cannot overwrite an identification failure (Section 29.2)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "implementation_kind": self.implementation_kind.value,
            "estimand": self.estimand.to_dict(),
            "effect": self.effect.to_dict(),
            "standard_error": self.standard_error.to_dict(),
            "p_value": self.p_value.to_dict(),
            "confidence_set": self.confidence_set.to_dict(),
            "identification": self.identification.value,
            "assumptions": self.assumptions.to_dict(),
            "instrument_strength": self.instrument_strength,
            "heterogeneity": self.heterogeneity,
            "selection_history": self.selection_history,
            "sensitivity": self.sensitivity,
            "reference_validation": self.reference_validation,
            "execution_witness": self.execution_witness.to_dict() if self.execution_witness else None,
            "claim_ceiling": self.claim_ceiling,
            "bar_increment": self.bar_increment,
            "diagnostics": self.diagnostics,
        }


@dataclass(frozen=True)
class ExperimentalResult:
    """Section 23: ADR-005 quarantine wrapper (nonpromotable by default, ENT334)."""

    result: Any
    method_id: str
    promotable: bool = False
    validation_status: str = "experimental"
    unresolved_obligations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.promotable:
            raise ValueError(
                "ExperimentalResult cannot be instantiated with promotable=True without an approved promotion gate (ENT334)."
            )

    def to_dict(self) -> dict[str, Any]:
        payload = self.result.to_dict() if hasattr(self.result, "to_dict") else self.result
        return {
            "method_id": self.method_id,
            "promotable": self.promotable,
            "validation_status": self.validation_status,
            "unresolved_obligations": list(self.unresolved_obligations),
            "result": payload,
        }
