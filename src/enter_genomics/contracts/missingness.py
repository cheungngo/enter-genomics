"""ENTER-SIS 3.0 (SIS-301 / EG-011) canonical typed missingness algebra.

Permanent invariant: MISS != 0.0. An unavailable scientific quantity must never
be silently coerced to 0.0 across engine boundaries.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class MissingnessViolationError(ValueError):
    """Raised when code attempts to coerce typed missingness to a numeric zero."""


class MissingReason(str, Enum):
    NOT_REQUESTED = "not_requested"
    NOT_RUN = "not_run"
    SOURCE_UNAVAILABLE = "source_unavailable"
    INPUT_MISSING = "input_missing"
    BACKEND_UNAVAILABLE = "backend_unavailable"
    UNSUPPORTED_INPUT = "unsupported_input"
    UNALIGNED_ALLELE = "unaligned_allele"
    AMBIGUOUS_VARIANT = "ambiguous_variant"
    INVALID_SCALE = "invalid_scale"
    INSUFFICIENT_COVERAGE = "insufficient_coverage"
    INSUFFICIENT_INFORMATION = "insufficient_information"
    UNDERPOWERED = "underpowered"
    NONCONVERGENCE = "nonconvergence"
    NUMERICAL_FAILURE = "numerical_failure"
    NOT_IDENTIFIED = "not_identified"
    INVALID_COVARIANCE = "invalid_covariance"
    GENE_NOT_MEASURED = "gene_not_measured"
    GENE_ANNOTATION_UNRESOLVED = "gene_annotation_unresolved"
    PROBE_AMBIGUOUS = "probe_ambiguous"
    BELOW_DETECTION_LIMIT = "below_detection_limit"
    OBSERVED_ZERO = "observed_zero"
    STRUCTURAL_ZERO = "structural_zero"
    ZERO_LIBRARY_SIZE = "zero_library_size"
    ZERO_DENOMINATOR = "zero_denominator"
    INSUFFICIENT_VARIANTS = "insufficient_variants"
    NO_VALID_INSTRUMENTS = "no_valid_instruments"
    CHR_X_NOT_COVERED = "chr_x_not_covered"
    COHORT_UNAVAILABLE = "cohort_unavailable"
    DOWNLOAD_FAILED = "download_failed"
    TRUNCATED_INPUT = "truncated_input"
    INVALID_SCHEMA = "invalid_schema"
    MODEL_NONCONVERGENCE = "model_nonconvergence"
    INSUFFICIENT_DONORS = "insufficient_donors"
    INSUFFICIENT_STATISTICAL_POWER = "insufficient_statistical_power"
    REFERENCE_PANEL_MISSING = "reference_panel_missing"


class MissingDataPolicy(str, Enum):
    STRICT = "STRICT"
    COMPLETE_CASE = "COMPLETE_CASE"
    TRAIN_FOLD_IMPUTATION = "TRAIN_FOLD_IMPUTATION"
    PARTIAL_PANEL = "PARTIAL_PANEL"
    STRUCTURAL_ZERO = "STRUCTURAL_ZERO"
    SENSITIVITY_ONLY = "SENSITIVITY_ONLY"


@dataclass(frozen=True)
class MissingWitness:
    reason: MissingReason
    source_engine: str
    operation_id: str
    stage: str
    detail: str = ""
    upstream_witnesses: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "reason": self.reason.value,
            "source_engine": self.source_engine,
            "operation_id": self.operation_id,
            "stage": self.stage,
            "detail": self.detail,
            "upstream_witnesses": list(self.upstream_witnesses),
        }


@dataclass(frozen=True)
class Lifted(Generic[T]):
    """Canonical missingness-preserving value wrapper (SIS-301)."""

    _value: T | None
    witness: MissingWitness | None = None

    @classmethod
    def observed(cls, value: T) -> "Lifted[T]":
        if value is None:
            raise MissingnessViolationError(
                "Lifted.observed(None) is forbidden; construct Lifted.missing(...) with a MissingWitness."
            )
        return cls(_value=value, witness=None)

    @classmethod
    def missing(
        cls,
        reason: MissingReason | str,
        *,
        source_engine: str = "enter-genomics",
        operation_id: str = "unspecified",
        stage: str = "unspecified",
        detail: str = "",
        upstream_witnesses: tuple[str, ...] = (),
    ) -> "Lifted[Any]":
        resolved = reason if isinstance(reason, MissingReason) else MissingReason(str(reason))
        return cls(
            _value=None,
            witness=MissingWitness(
                reason=resolved,
                source_engine=source_engine,
                operation_id=operation_id,
                stage=stage,
                detail=detail,
                upstream_witnesses=tuple(upstream_witnesses),
            ),
        )

    @property
    def is_missing(self) -> bool:
        return self.witness is not None

    @property
    def is_observed(self) -> bool:
        return self.witness is None

    def unwrap(self) -> T:
        if self.witness is not None:
            raise MissingnessViolationError(
                f"Cannot unwrap missing value (reason={self.witness.reason.value}, detail={self.witness.detail!r})."
            )
        return self._value  # type: ignore[return-value]

    def __float__(self) -> float:
        if self.is_missing:
            raise MissingnessViolationError("MISS != 0.0: cannot coerce missing Lifted value to float.")
        return float(self._value)  # type: ignore[arg-type]

    def __int__(self) -> int:
        if self.is_missing:
            raise MissingnessViolationError("MISS != 0.0: cannot coerce missing Lifted value to int.")
        return int(self._value)  # type: ignore[arg-type]

    def __bool__(self) -> bool:
        if self.is_missing:
            raise MissingnessViolationError("Cannot evaluate truthiness of missing Lifted value.")
        return bool(self._value)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Lifted):
            if self.is_missing or other.is_missing:
                return False
            return bool(self._value == other._value)
        if self.is_missing:
            return False
        return bool(self._value == other)

    def to_dict(self) -> dict[str, Any]:
        if self.witness is not None:
            return {"state": "MISSING", "witness": self.witness.to_dict()}
        return {"state": "OBSERVED", "value": self._value}


def adapt_engine_missing(value: Any, *, source_engine: str, operation_id: str = "adapt", stage: str = "exchange") -> Lifted[Any]:
    """Losslessly adapt missingness objects from any of the seven ENTER engines."""
    if isinstance(value, Lifted):
        return value
    # Duck-type enter_core.Lifted, cgr_enter.LiftedValue, enter_twas.MissingSentinel
    cls_name = type(value).__name__
    if getattr(value, "is_missing", False) is True or cls_name in {"MissingSentinel", "_MissingSentinel"}:
        raw_reason = getattr(value, "reason", None) or getattr(value, "missing_reason", None)
        detail = str(getattr(value, "detail", "") or raw_reason or cls_name)
        reason = MissingReason.INPUT_MISSING
        if raw_reason is not None:
            r_str = str(getattr(raw_reason, "value", raw_reason)).lower()
            for candidate in MissingReason:
                if candidate.value in r_str or r_str in candidate.value:
                    reason = candidate
                    break
        return Lifted.missing(reason, source_engine=source_engine, operation_id=operation_id, stage=stage, detail=detail)
    if hasattr(value, "unwrap") and callable(value.unwrap):
        return Lifted.observed(value.unwrap())
    if hasattr(value, "value") and cls_name in {"LiftedValue", "Lifted"}:
        return Lifted.observed(value.value)
    if value is None:
        return Lifted.missing(MissingReason.INPUT_MISSING, source_engine=source_engine, operation_id=operation_id, stage=stage, detail="None input")
    return Lifted.observed(value)
