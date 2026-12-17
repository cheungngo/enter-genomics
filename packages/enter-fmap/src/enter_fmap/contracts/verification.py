"""Verification report contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class GateOutcome:
    gate_id: str
    passed: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "passed": self.passed,
            "detail": self.detail,
        }


@dataclass(frozen=True)
class VerificationReport:
    target_id: str
    passed: bool
    checks: tuple[GateOutcome, ...]
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "passed": self.passed,
            "bar_increment": self.bar_increment,
            "checks": [c.to_dict() for c in self.checks],
            "errors": list(self.errors),
            "warnings": list(self.warnings),
        }
