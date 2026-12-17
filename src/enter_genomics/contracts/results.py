"""ENTER-SIS 3.0 (SIS-306 / SIS-307 / EG-012) unified ScientificResultV3 envelope."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any

import numpy as np

from enter_genomics.version import BAR_INCREMENT


def freeze_value(obj: Any) -> Any:
    """Recursively freeze dicts, lists, sets, and numpy arrays."""
    if isinstance(obj, dict):
        return MappingProxyType({k: freeze_value(v) for k, v in obj.items()})
    if isinstance(obj, (list, tuple)):
        return tuple(freeze_value(v) for v in obj)
    if isinstance(obj, set):
        return frozenset(freeze_value(v) for v in obj)
    if isinstance(obj, np.ndarray):
        arr = obj.copy()
        arr.setflags(write=False)
        return arr
    return obj


def _to_jsonable(obj: Any) -> Any:
    if isinstance(obj, MappingProxyType):
        return {str(k): _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, dict):
        return {str(k): _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, frozenset, set)):
        return [_to_jsonable(v) for v in obj]
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return obj.to_dict()
    return obj


class UncertaintyKind(str, Enum):
    STANDARD_ERROR = "standard_error"
    CONFIDENCE_INTERVAL = "confidence_interval"
    CONFIDENCE_SET = "confidence_set"
    CREDIBLE_INTERVAL = "credible_interval"
    POSTERIOR_PROBABILITY = "posterior_probability"
    BOOTSTRAP_INTERVAL = "bootstrap_interval"
    JACKKNIFE_UNCERTAINTY = "jackknife_uncertainty"
    MONTE_CARLO_ERROR = "monte_carlo_error"
    DETERMINISTIC_SENSITIVITY_REGION = "deterministic_sensitivity_region"
    UNIDENTIFIED_PARAMETER_REGION = "unidentified_parameter_region"


class ObservationState(str, Enum):
    OBSERVED = "OBSERVED"
    OBSERVED_UNDERPOWERED = "OBSERVED_UNDERPOWERED"
    MISSING = "MISSING"
    NOT_REQUESTED = "NOT_REQUESTED"
    NOT_RUN = "NOT_RUN"
    UNAVAILABLE = "UNAVAILABLE"
    FAILED = "FAILED"
    UNSUPPORTED = "UNSUPPORTED"


class IdentificationState(str, Enum):
    POINT_IDENTIFIED_UNDER_ASSUMPTIONS = "POINT_IDENTIFIED_UNDER_ASSUMPTIONS"
    PARTIALLY_IDENTIFIED = "PARTIALLY_IDENTIFIED"
    WEAKLY_IDENTIFIED = "WEAKLY_IDENTIFIED"
    UNIDENTIFIED = "UNIDENTIFIED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class ValidationState(str, Enum):
    ANALYTICALLY_VERIFIED = "ANALYTICALLY_VERIFIED"
    REFERENCE_COMPARED = "REFERENCE_COMPARED"
    CALIBRATED_WITHIN_SCOPE = "CALIBRATED_WITHIN_SCOPE"
    COMPUTED_UNVALIDATED = "COMPUTED_UNVALIDATED"
    NOT_VALIDATED = "NOT_VALIDATED"


class ImplementationKind(str, Enum):
    OFFICIAL_REFERENCE_WRAPPER = "official_reference_wrapper"
    NATIVE_REIMPLEMENTATION = "native_reimplementation"
    NATIVE_EXTENSION = "native_extension"
    NATIVE_APPROXIMATION = "native_approximation"
    EXPERIMENTAL_RESEARCH = "experimental_research"


class ImplementationAvailability(str, Enum):
    CONTRACT_ONLY = "contract_only"
    NOT_INSTALLED = "not_installed"
    AVAILABLE = "available"
    PROBE_FAILED = "probe_failed"
    EXECUTED = "executed"


@dataclass(frozen=True)
class Uncertainty:
    kind: UncertaintyKind
    value: Any
    level: float | None = None
    note: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", freeze_value(self.value))

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind.value,
            "value": _to_jsonable(self.value),
            "level": self.level,
            "note": self.note,
        }


@dataclass(frozen=True)
class ScientificResultV3:
    result_id: str
    study_id: str
    hypothesis_id: str
    engine: str
    method_id: str
    method_version: str
    estimand: str
    value: Any
    uncertainty: Uncertainty | None
    observation_state: ObservationState
    identification_state: IdentificationState
    validation_state: ValidationState
    implementation_kind: ImplementationKind
    assumption_ids: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    witness_ids: tuple[str, ...] = ()
    obligation_ids: tuple[str, ...] = ()
    provenance_id: str = ""
    experimental: bool = False
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError(f"Standing invariant violation: BAR_INCREMENT must be 0, got {self.bar_increment}.")
        object.__setattr__(self, "value", freeze_value(self.value))
        object.__setattr__(self, "assumption_ids", tuple(self.assumption_ids))
        object.__setattr__(self, "evidence_ids", tuple(self.evidence_ids))
        object.__setattr__(self, "witness_ids", tuple(self.witness_ids))
        object.__setattr__(self, "obligation_ids", tuple(self.obligation_ids))

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SIS-3.0/ScientificResultV3",
            "result_id": self.result_id,
            "study_id": self.study_id,
            "hypothesis_id": self.hypothesis_id,
            "engine": self.engine,
            "method_id": self.method_id,
            "method_version": self.method_version,
            "estimand": self.estimand,
            "value": _to_jsonable(self.value),
            "uncertainty": self.uncertainty.to_dict() if self.uncertainty is not None else None,
            "observation_state": self.observation_state.value,
            "identification_state": self.identification_state.value,
            "validation_state": self.validation_state.value,
            "implementation_kind": self.implementation_kind.value,
            "assumption_ids": list(self.assumption_ids),
            "evidence_ids": list(self.evidence_ids),
            "witness_ids": list(self.witness_ids),
            "obligation_ids": list(self.obligation_ids),
            "provenance_id": self.provenance_id,
            "experimental": self.experimental,
            "bar_increment": self.bar_increment,
        }
