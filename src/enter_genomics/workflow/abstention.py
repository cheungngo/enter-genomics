"""Typed computational abstention and execution attempt records (ENTER-ABSTAIN / EG-704).

Timeout, memory exhaustion, iteration-limit non-convergence, or missing backends
must emit explicit typed abstention/missingness records and never substitute 0.0
or silently fabricate a null scientific result.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class AbstentionReason(str, Enum):
    TIMEOUT = "TIMEOUT"
    MEMORY_LIMIT = "MEMORY_LIMIT"
    ITERATION_LIMIT = "ITERATION_LIMIT"
    NON_CONVERGENCE = "NON_CONVERGENCE"
    BACKEND_UNAVAILABLE = "BACKEND_UNAVAILABLE"
    EMPIRICAL_DISPATCH_REFUSED = "EMPIRICAL_DISPATCH_REFUSED"
    MISSING_REQUIRED_INPUT = "MISSING_REQUIRED_INPUT"
    NUMERICAL_INSTABILITY = "NUMERICAL_INSTABILITY"
    RESOURCE_BUDGET_EXCEEDED = "RESOURCE_BUDGET_EXCEEDED"


class AttemptOutcome(str, Enum):
    COMPLETED = "COMPLETED"
    ABSTAINED = "ABSTAINED"
    REFUSED = "REFUSED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class AbstentionRecord:
    """Explicit non-zero typed abstention record (EG-704 / INV-002)."""

    task_id: str
    engine: str
    reason: AbstentionReason
    detail: str
    observation_state: str = "COMPUTATION_ABSTAINED"
    substituted_zero: bool = False
    counts_as_null_evidence: bool = False

    def __post_init__(self) -> None:
        if self.substituted_zero:
            raise ValueError("AbstentionRecord cannot substitute numerical 0.0 (INV-002 / EG-704).")
        if self.counts_as_null_evidence:
            raise ValueError("Computational abstention cannot count as evidence of a null effect (EG-704).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "engine": self.engine,
            "reason": self.reason.value,
            "detail": self.detail,
            "observation_state": self.observation_state,
            "substituted_zero": False,
            "counts_as_null_evidence": False,
        }


@dataclass(frozen=True)
class ComputationAttempt:
    """Audit record for a single task execution attempt."""

    attempt_id: str
    task_id: str
    engine: str
    execution_mode: str
    backend_kind: str
    outcome: AttemptOutcome
    input_artifact_ids: tuple[str, ...] = ()
    abstention: AbstentionRecord | None = None
    elapsed_ms: float | None = None

    def __post_init__(self) -> None:
        if self.outcome is AttemptOutcome.ABSTAINED and self.abstention is None:
            raise ValueError("ABSTAINED ComputationAttempt requires an AbstentionRecord.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "attempt_id": self.attempt_id,
            "task_id": self.task_id,
            "engine": self.engine,
            "execution_mode": self.execution_mode,
            "backend_kind": self.backend_kind,
            "outcome": self.outcome.value,
            "input_artifact_ids": list(self.input_artifact_ids),
            "abstention": self.abstention.to_dict() if self.abstention is not None else None,
            "elapsed_ms": self.elapsed_ms,
        }
