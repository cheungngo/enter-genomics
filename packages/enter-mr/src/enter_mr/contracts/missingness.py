"""MR-005: Typed missingness preserving the standing invariant MISS != 0.0."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Generic, TypeVar

T = TypeVar("T")

BAR_INCREMENT: int = 0


class MissingReason(str, Enum):
    """Typed reasons why a causal quantity or diagnostic is unavailable."""

    NO_ELIGIBLE_INSTRUMENTS = "NO_ELIGIBLE_INSTRUMENTS"
    UNRESOLVED_ALLELE_ORIENTATION = "UNRESOLVED_ALLELE_ORIENTATION"
    UNVERIFIED_SAMPLE_OVERLAP = "UNVERIFIED_SAMPLE_OVERLAP"
    LD_REFERENCE_MISMATCH = "LD_REFERENCE_MISMATCH"
    MISSING_CROSS_TRAIT_COVARIANCE = "MISSING_CROSS_TRAIT_COVARIANCE"
    ZERO_EXPOSURE_ASSOCIATION = "ZERO_EXPOSURE_ASSOCIATION"
    INSUFFICIENT_INSTRUMENT_RANK = "INSUFFICIENT_INSTRUMENT_RANK"
    WEAK_CONDITIONAL_STRENGTH = "WEAK_CONDITIONAL_STRENGTH"
    UNIDENTIFIABLE_DIRECT_EFFECT = "UNIDENTIFIABLE_DIRECT_EFFECT"
    UNAVAILABLE_FAMILY_STRUCTURE = "UNAVAILABLE_FAMILY_STRUCTURE"
    INSUFFICIENT_TEMPORAL_VARIATION = "INSUFFICIENT_TEMPORAL_VARIATION"
    RANK_PRESERVATION_UNRESOLVED = "RANK_PRESERVATION_UNRESOLVED"
    OPTIMIZER_FAILED = "OPTIMIZER_FAILED"
    POSTERIOR_NONCONVERGENCE = "POSTERIOR_NONCONVERGENCE"
    REFERENCE_BACKEND_UNAVAILABLE = "REFERENCE_BACKEND_UNAVAILABLE"


@dataclass(frozen=True)
class Lifted(Generic[T]):
    """Typed value wrapper enforcing MISS != 0.0.

    Missing values never compare equal to 0, 0.0, False, or another missing
    value, and cannot be coerced to float or int.
    """

    _value: T | None
    is_missing: bool
    reason: MissingReason | None = None
    detail: str = ""

    @classmethod
    def observed(cls, value: T) -> Lifted[T]:
        if isinstance(value, bool):
            return cls(_value=value, is_missing=False)
        if isinstance(value, (int, float)):
            if value != value or value in (float("inf"), float("-inf")):
                raise ValueError("Non-finite numerical value cannot be wrapped as observed; use Lifted.missing().")
        if value is None:
            raise ValueError("None cannot be wrapped as observed; use Lifted.missing().")
        return cls(_value=value, is_missing=False)

    @classmethod
    def missing(cls, reason: MissingReason, detail: str = "") -> Lifted[Any]:
        if not isinstance(reason, MissingReason):
            raise TypeError(f"reason must be a MissingReason, got {type(reason).__name__}")
        return cls(_value=None, is_missing=True, reason=reason, detail=detail)

    @property
    def is_observed(self) -> bool:
        return not self.is_missing

    def unwrap(self) -> T:
        if self.is_missing or self._value is None:
            raise ValueError(
                f"Cannot unwrap missing Lifted value (reason={self.reason}, detail={self.detail!r})"
            )
        return self._value

    def to_dict(self) -> dict[str, Any]:
        if self.is_missing:
            return {
                "status": "MISSING",
                "reason": self.reason.value if self.reason else None,
                "detail": self.detail,
            }
        return {
            "status": "OBSERVED",
            "value": self._value,
        }

    def __bool__(self) -> bool:
        raise TypeError("Lifted values cannot be implicitly coerced to bool; check .is_observed or .is_missing.")

    def __float__(self) -> float:
        if self.is_missing:
            raise TypeError("Missing Lifted value cannot be coerced to float (MISS != 0.0).")
        return float(self.unwrap())  # type: ignore[arg-type]

    def __eq__(self, other: object) -> bool:
        if self.is_missing:
            return False
        if isinstance(other, Lifted):
            if other.is_missing:
                return False
            return bool(self._value == other._value)
        return bool(self._value == other)

    def __ne__(self, other: object) -> bool:
        return not self.__eq__(other)
