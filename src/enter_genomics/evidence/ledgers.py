"""Seven coordinated scientific ledgers with check-derived status (ENTER-SIS 4.0 / Section 14)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.version import BAR_INCREMENT


class LedgerStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    NOT_RUN = "NOT_RUN"


CANONICAL_LEDGERS: Mapping[str, str] = {
    "L1": "data",
    "L2": "execution",
    "L3": "statistical",
    "L4": "identification",
    "L5": "independence",
    "L6": "validation",
    "L7": "claims",
}


def evaluate_ledger_status(
    *,
    prerequisites_verified: bool,
    checks_executed: bool,
    violations: Sequence[str] = (),
) -> LedgerStatus:
    """Derive ledger status strictly from executed checks (zero hardcoded PASS)."""
    if not prerequisites_verified:
        return LedgerStatus.BLOCKED
    if not checks_executed:
        return LedgerStatus.NOT_RUN
    if violations:
        return LedgerStatus.FAILED
    return LedgerStatus.PASSED


@dataclass
class SevenLedgerSuite:
    data: list[dict[str, Any]] = field(default_factory=list)            # L1 Data and provenance
    execution: list[dict[str, Any]] = field(default_factory=list)       # L2 Execution
    statistical: list[dict[str, Any]] = field(default_factory=list)     # L3 Statistical inference
    identification: list[dict[str, Any]] = field(default_factory=list)  # L4 Identification
    independence: list[dict[str, Any]] = field(default_factory=list)    # L5 Evidence independence
    validation: list[dict[str, Any]] = field(default_factory=list)      # L6 Validation
    claims: list[dict[str, Any]] = field(default_factory=list)          # L7 Claims and obligations
    subledgers: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def add_subledger_entry(self, subledger_id: str, entry: dict[str, Any]) -> None:
        """Attach a named study-specific subledger (e.g. L1.spatial_coverage, L4.mediation_identification)."""
        prefix = subledger_id.split(".", 1)[0]
        if prefix not in CANONICAL_LEDGERS:
            raise ValueError(f"Subledger '{subledger_id}' must start with a canonical ledger prefix L1..L7.")
        self.subledgers.setdefault(subledger_id, []).append(dict(entry))

    def ledger_statuses(self) -> dict[str, str]:
        """Compute check-derived status for each canonical ledger L1..L7 without hardcoding PASS."""
        out: dict[str, str] = {}
        for lid, attr in CANONICAL_LEDGERS.items():
            entries = getattr(self, attr)
            if not entries:
                out[lid] = LedgerStatus.NOT_RUN.value
                continue
            statuses = {str(e.get("status", "NOT_RUN")).upper() for e in entries}
            if "BLOCKED" in statuses:
                out[lid] = LedgerStatus.BLOCKED.value
            elif "FAILED" in statuses:
                out[lid] = LedgerStatus.FAILED.value
            elif statuses == {"PASSED"}:
                out[lid] = LedgerStatus.PASSED.value
            else:
                out[lid] = LedgerStatus.NOT_RUN.value
        return out

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "data": self.data,
            "execution": self.execution,
            "statistical": self.statistical,
            "identification": self.identification,
            "independence": self.independence,
            "validation": self.validation,
            "claims": self.claims,
        }
        if self.subledgers:
            payload["subledgers"] = self.subledgers
            payload["statuses"] = self.ledger_statuses()
            payload["bar_increment"] = BAR_INCREMENT
        return payload
