"""Typed missingness contract (L2 — Inputs, FMAP-INV-002, FMAP-INV-021)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import MissingnessViolationError


class MissingnessState(str, Enum):
    """Ten-state missingness taxonomy preserving OBSERVED_ZERO != missing."""

    OBSERVED = "observed"
    OBSERVED_ZERO = "observed_zero"
    NOT_MEASURED = "not_measured"
    NOT_AVAILABLE = "not_available"
    NOT_APPLICABLE = "not_applicable"
    FILTERED = "filtered"
    FAILED_VALIDATION = "failed_validation"
    BELOW_REPORTING_LIMIT = "below_reporting_limit"
    STRUCTURALLY_MISSING = "structurally_missing"
    UNKNOWN = "unknown"


NON_OBSERVED_STATES: frozenset[MissingnessState] = frozenset({
    MissingnessState.NOT_MEASURED,
    MissingnessState.NOT_AVAILABLE,
    MissingnessState.NOT_APPLICABLE,
    MissingnessState.FILTERED,
    MissingnessState.FAILED_VALIDATION,
    MissingnessState.BELOW_REPORTING_LIMIT,
    MissingnessState.STRUCTURALLY_MISSING,
    MissingnessState.UNKNOWN,
})


@dataclass(frozen=True)
class MissingWitness:
    """Explicit witness recording observed vs missing status without zero coercion."""

    field_name: str
    state: MissingnessState
    observed_value: float | None = None
    reason: str = ""
    evidence_ref: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.field_name, str) or not self.field_name.strip():
            raise MissingnessViolationError("MissingWitness.field_name must be non-empty.")
        if not isinstance(self.state, MissingnessState):
            raise MissingnessViolationError(f"Invalid MissingnessState: {self.state!r}")

        if self.state in NON_OBSERVED_STATES:
            if self.observed_value is not None:
                raise MissingnessViolationError(
                    f"Non-observed state {self.state.value!r} for {self.field_name!r} "
                    f"must not carry a numeric observed_value ({self.observed_value!r}); MISS != 0.0."
                )
        elif self.state is MissingnessState.OBSERVED_ZERO:
            if self.observed_value is None or self.observed_value != 0.0:
                raise MissingnessViolationError(
                    f"OBSERVED_ZERO for {self.field_name!r} requires observed_value == 0.0."
                )
        elif self.state is MissingnessState.OBSERVED:
            if self.observed_value is None or not math.isfinite(self.observed_value):
                raise MissingnessViolationError(
                    f"OBSERVED for {self.field_name!r} requires a finite numeric observed_value."
                )

    @property
    def is_missing(self) -> bool:
        return self.state in NON_OBSERVED_STATES

    @property
    def is_observed_zero(self) -> bool:
        return self.state is MissingnessState.OBSERVED_ZERO

    def as_float(self) -> float:
        """Return observed float or raise MissingnessViolationError (never returns 0.0 for missing)."""
        if self.is_missing or self.observed_value is None:
            raise MissingnessViolationError(
                f"Cannot coerce missing field {self.field_name!r} (state={self.state.value}) to float."
            )
        return float(self.observed_value)

    def to_dict(self) -> dict[str, Any]:
        return {
            "field_name": self.field_name,
            "state": self.state.value,
            "observed_value": self.observed_value,
            "reason": self.reason,
            "evidence_ref": self.evidence_ref,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MissingWitness":
        return cls(
            field_name=str(data["field_name"]),
            state=MissingnessState(data["state"]),
            observed_value=data.get("observed_value"),
            reason=str(data.get("reason", "")),
            evidence_ref=data.get("evidence_ref"),
        )
