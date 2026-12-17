"""MR-002 & MR-426: Method-indexed instrumental-variable assumption ledger.

A nonsignificant pleiotropy diagnostic must never mark the exclusion restriction as proven (ENT303).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AssumptionState(str, Enum):
    REQUIRED = "required"
    DECLARED = "declared"
    SUPPORTED_BY_DESIGN = "supported_by_design"
    DIAGNOSTICALLY_ASSESSED = "diagnostically_assessed"
    EMPIRICALLY_SUPPORTED = "empirically_supported"
    DIAGNOSTIC_WARNING = "diagnostic_warning"
    CONTRADICTED = "contradicted"
    UNTESTABLE = "untestable"
    UNRESOLVED = "unresolved"
    NOT_TESTABLE_FROM_AVAILABLE_DATA = "not_testable_from_available_data"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


UNTESTABLE_DIRECTLY: frozenset[str] = frozenset(
    {
        "exclusion_restriction",
        "inside",
        "rank_preservation",
    }
)


@dataclass(frozen=True)
class AssumptionEntry:
    name: str
    state: AssumptionState
    supporting_evidence: str
    directly_testable: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.state, AssumptionState):
            raise TypeError(f"state must be AssumptionState, got {type(self.state).__name__}")
        key = self.name.strip().lower().replace(" ", "_")
        if key in UNTESTABLE_DIRECTLY and self.state == AssumptionState.EMPIRICALLY_SUPPORTED:
            raise ValueError(
                f"Assumption '{self.name}' is not directly provable by a nonsignificant diagnostic "
                f"and cannot be marked EMPIRICALLY_SUPPORTED (ENT303)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "state": self.state.value,
            "supporting_evidence": self.supporting_evidence,
            "directly_testable": self.directly_testable,
        }


@dataclass
class AssumptionLedger:
    """Tracks IV and method-specific assumptions separately."""

    entries: dict[str, AssumptionEntry] = field(default_factory=dict)
    assumption_family: str = "registered_ivw_model"

    @classmethod
    def default_classical(cls, assumption_family: str = "registered_ivw_model") -> AssumptionLedger:
        ledger = cls(assumption_family=assumption_family)
        ledger.set("instrument_relevance", AssumptionState.UNKNOWN, "Pending strength diagnostics", True)
        ledger.set("independence", AssumptionState.NOT_TESTABLE_FROM_AVAILABLE_DATA, "Population GWAS only; unverified", False)
        ledger.set(
            "exclusion_restriction",
            AssumptionState.UNTESTABLE,
            "Directly untestable; sensitivity analyses only",
            False,
        )
        ledger.set("inside", AssumptionState.UNKNOWN, "Not established by Egger intercept", False)
        ledger.set("sample_independence", AssumptionState.UNKNOWN, "Overlap metadata pending", True)
        ledger.set("ld_specification", AssumptionState.NOT_APPLICABLE, "Independent instruments declared", True)
        ledger.set("effect_homogeneity", AssumptionState.UNKNOWN, "Individual-level data unavailable", False)
        ledger.set("rank_preservation", AssumptionState.NOT_APPLICABLE, "Linear analysis", False)
        return ledger

    @classmethod
    def default_cml(cls) -> AssumptionLedger:
        """Method-specific assumption ledger for MR-cML (MR-406, MR-426)."""
        ledger = cls(assumption_family="plurality_cml")
        ledger.set("instrument_relevance", AssumptionState.REQUIRED, "Exposure association required for MR-cML", True)
        ledger.set("plurality_valid", AssumptionState.UNRESOLVED, "Plurality of valid instruments assumed by MR-cML", False)
        ledger.set("exclusion_restriction", AssumptionState.UNTESTABLE, "Relaxed to plurality-valid direct effects; untestable", False)
        ledger.set("independence", AssumptionState.NOT_TESTABLE_FROM_AVAILABLE_DATA, "Instrument independence unverified in summary data", False)
        ledger.set("sample_independence", AssumptionState.UNKNOWN, "Depends on declared overlap covariance", True)
        return ledger

    def set(
        self,
        name: str,
        state: AssumptionState,
        supporting_evidence: str,
        directly_testable: bool = True,
    ) -> None:
        self.entries[name] = AssumptionEntry(
            name=name,
            state=state,
            supporting_evidence=supporting_evidence,
            directly_testable=directly_testable,
        )

    def get(self, name: str) -> AssumptionEntry | None:
        return self.entries.get(name)

    def contradicted_assumptions(self) -> list[str]:
        return [k for k, v in self.entries.items() if v.state == AssumptionState.CONTRADICTED]

    def unresolved_assumptions(self) -> list[str]:
        return [
            k
            for k, v in self.entries.items()
            if v.state
            in (
                AssumptionState.UNKNOWN,
                AssumptionState.UNTESTABLE,
                AssumptionState.UNRESOLVED,
                AssumptionState.NOT_TESTABLE_FROM_AVAILABLE_DATA,
                AssumptionState.DIAGNOSTIC_WARNING,
            )
        ]

    def to_dict(self) -> dict[str, Any]:
        return {k: v.to_dict() for k, v in self.entries.items()}


@dataclass
class MethodAssumptionRegistry:
    """Method-indexed assumption ledger preserving every estimator's assumptions (MR-426)."""

    by_method: dict[str, AssumptionLedger] = field(default_factory=dict)

    def register(self, method_id: str, ledger: AssumptionLedger) -> None:
        self.by_method[method_id] = ledger

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "method_indexed_assumptions_v2",
            "methods": {
                m: {
                    "assumption_family": led.assumption_family,
                    "unresolved": led.unresolved_assumptions(),
                    "contradicted": led.contradicted_assumptions(),
                    "entries": led.to_dict(),
                }
                for m, led in self.by_method.items()
            },
        }
