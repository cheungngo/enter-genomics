"""MR-003 & MR-004: Identification status and full confidence-set topologies."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class IdentificationStatus(str, Enum):
    IDENTIFIED_UNDER_ASSUMPTIONS = "identified_under_assumptions"
    WEAKLY_IDENTIFIED = "weakly_identified"
    PARTIALLY_IDENTIFIED = "partially_identified"
    SET_IDENTIFIED = "set_identified"
    NOT_IDENTIFIED = "not_identified"
    ASSUMPTION_CONFLICT = "assumption_conflict"
    INSUFFICIENT_INFORMATION = "insufficient_information"
    OUTSIDE_VALIDATED_SCOPE = "outside_validated_scope"


class ConfidenceSetKind(str, Enum):
    BOUNDED = "bounded"
    UNBOUNDED_LEFT = "unbounded_left"
    UNBOUNDED_RIGHT = "unbounded_right"
    DISCONNECTED = "disconnected"
    ENTIRE_REAL_LINE = "entire_real_line"
    EMPTY = "empty"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ConfidenceSet:
    """Preserves full set topology for weak-instrument-robust inference (MR-004, ENT310)."""

    kind: ConfidenceSetKind
    intervals: tuple[tuple[float, float], ...] = ()
    level: float = 0.95
    method: str = "wald"
    diagnostic_note: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.kind, ConfidenceSetKind):
            raise TypeError(f"kind must be ConfidenceSetKind, got {type(self.kind).__name__}")
        if not (0.0 < self.level < 1.0):
            raise ValueError(f"Confidence level must lie in (0, 1), got {self.level}")
        if self.kind == ConfidenceSetKind.BOUNDED:
            if len(self.intervals) != 1:
                raise ValueError("BOUNDED confidence set must have exactly one finite interval.")
            lo, hi = self.intervals[0]
            if lo > hi or lo == float("-inf") or hi == float("inf"):
                raise ValueError(f"Invalid finite interval for BOUNDED set: {(lo, hi)}")
        elif self.kind == ConfidenceSetKind.DISCONNECTED:
            if len(self.intervals) < 2:
                raise ValueError("DISCONNECTED confidence set must have at least two disjoint intervals.")

    @classmethod
    def bounded(cls, lower: float, upper: float, level: float = 0.95, method: str = "wald") -> ConfidenceSet:
        return cls(kind=ConfidenceSetKind.BOUNDED, intervals=((float(lower), float(upper)),), level=level, method=method)

    @classmethod
    def entire_real_line(cls, level: float = 0.95, method: str = "fieller", note: str = "") -> ConfidenceSet:
        return cls(
            kind=ConfidenceSetKind.ENTIRE_REAL_LINE,
            intervals=((float("-inf"), float("inf")),),
            level=level,
            method=method,
            diagnostic_note=note or "All real values compatible at nominal level (uninformative / weak instrument).",
        )

    @classmethod
    def empty(cls, level: float = 0.95, method: str = "anderson_rubin", note: str = "") -> ConfidenceSet:
        return cls(
            kind=ConfidenceSetKind.EMPTY,
            intervals=(),
            level=level,
            method=method,
            diagnostic_note=note or "Empty confidence set: model misspecification or heterogeneity detected.",
        )

    @classmethod
    def unavailable(cls, level: float = 0.95, method: str = "unavailable", note: str = "") -> ConfidenceSet:
        return cls(
            kind=ConfidenceSetKind.UNAVAILABLE,
            intervals=(),
            level=level,
            method=method,
            diagnostic_note=note,
        )

    def as_finite_interval(self) -> tuple[float, float]:
        """Explicitly rejects non-bounded sets rather than silently coercing them (ENT310)."""
        if self.kind != ConfidenceSetKind.BOUNDED:
            raise ValueError(
                f"Cannot convert {self.kind.value} confidence set to an ordinary finite interval (ENT310)."
            )
        return self.intervals[0]

    def contains(self, value: float) -> bool:
        return any(lo <= value <= hi for lo, hi in self.intervals)

    def to_dict(self) -> dict[str, Any]:
        def _fmt(v: float) -> float | str:
            if v == float("inf"):
                return "inf"
            if v == float("-inf"):
                return "-inf"
            return v

        return {
            "kind": self.kind.value,
            "intervals": [[_fmt(lo), _fmt(hi)] for lo, hi in self.intervals],
            "level": self.level,
            "method": self.method,
            "diagnostic_note": self.diagnostic_note,
        }
