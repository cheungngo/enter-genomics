"""Formal workflow task state machine and dependency enforcement (BUG-006)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from enter_genomics.errors import InvalidTaskStateError


class TaskState(str, Enum):
    REGISTERED = "registered"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    REFUSED = "refused"
    BLOCKED = "blocked"
    FAILED = "failed"
    UNAVAILABLE = "unavailable"
    SKIPPED = "skipped"
    CACHED_VERIFIED = "cached_verified"


TERMINAL_FAILURE_STATES: frozenset[TaskState] = frozenset({
    TaskState.FAILED,
    TaskState.REFUSED,
    TaskState.BLOCKED,
    TaskState.UNAVAILABLE,
})

ALLOWED_TRANSITIONS: dict[TaskState, frozenset[TaskState]] = {
    TaskState.REGISTERED: frozenset({
        TaskState.READY,
        TaskState.BLOCKED,
        TaskState.REFUSED,
        TaskState.UNAVAILABLE,
        TaskState.SKIPPED,
    }),
    TaskState.READY: frozenset({
        TaskState.RUNNING,
        TaskState.BLOCKED,
        TaskState.REFUSED,
        TaskState.UNAVAILABLE,
        TaskState.CACHED_VERIFIED,
    }),
    TaskState.RUNNING: frozenset({
        TaskState.COMPLETED,
        TaskState.FAILED,
        TaskState.REFUSED,
    }),
    TaskState.COMPLETED: frozenset(),
    TaskState.FAILED: frozenset(),
    TaskState.REFUSED: frozenset(),
    TaskState.BLOCKED: frozenset(),
    TaskState.UNAVAILABLE: frozenset(),
    TaskState.SKIPPED: frozenset(),
    TaskState.CACHED_VERIFIED: frozenset(),
}


@dataclass
class TaskRecord:
    task_id: str
    engine: str
    depends_on: tuple[str, ...]
    state: TaskState = TaskState.REGISTERED
    witness_id: str | None = None
    reason: str | None = None
    history: list[str] = field(default_factory=lambda: [TaskState.REGISTERED.value])

    def to_ledger_entry(self, *, execution_mode: str) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "engine": self.engine,
            "depends_on": list(self.depends_on),
            "state": self.state.value,
            "witness_id": self.witness_id,
            "reason": self.reason,
            "execution_mode": execution_mode,
            "state_history": list(self.history),
        }


class TaskStateManager:
    """Enforces formal DAG task transitions, dependency blocking, and execution witnesses."""

    def __init__(self) -> None:
        self._records: dict[str, TaskRecord] = {}

    def register(self, task_id: str, engine: str, depends_on: tuple[str, ...] | list[str]) -> TaskRecord:
        if task_id in self._records:
            raise InvalidTaskStateError(f"Duplicate task_id registered: {task_id!r}", stage="task_registration")
        rec = TaskRecord(task_id=task_id, engine=engine, depends_on=tuple(depends_on))
        self._records[task_id] = rec
        return rec

    def get(self, task_id: str) -> TaskRecord:
        if task_id not in self._records:
            raise InvalidTaskStateError(f"Unknown task_id: {task_id!r}", stage="task_lookup")
        return self._records[task_id]

    def transition(
        self,
        task_id: str,
        target: TaskState,
        *,
        witness_id: str | None = None,
        reason: str | None = None,
    ) -> TaskRecord:
        rec = self.get(task_id)
        allowed = ALLOWED_TRANSITIONS.get(rec.state, frozenset())
        if target not in allowed:
            raise InvalidTaskStateError(
                f"Invalid state transition for task {task_id!r}: {rec.state.value} -> {target.value}",
                stage="task_transition",
            )
        if target in {TaskState.COMPLETED, TaskState.CACHED_VERIFIED} and not witness_id:
            raise InvalidTaskStateError(
                f"Task {task_id!r} cannot enter {target.value!r} without a non-empty execution witness_id.",
                stage="task_transition",
            )
        rec.state = target
        rec.history.append(target.value)
        if witness_id is not None:
            rec.witness_id = witness_id
        if reason is not None:
            rec.reason = reason
        return rec

    def failed_dependencies(self, task_id: str) -> list[str]:
        rec = self.get(task_id)
        blocking: list[str] = []
        for dep in rec.depends_on:
            dep_rec = self.get(dep)
            if dep_rec.state in TERMINAL_FAILURE_STATES or dep_rec.state != TaskState.COMPLETED:
                blocking.append(f"{dep}:{dep_rec.state.value}")
        return blocking

    def all_completed(self) -> bool:
        return bool(self._records) and all(
            r.state in {TaskState.COMPLETED, TaskState.CACHED_VERIFIED}
            for r in self._records.values()
        )

    def records(self) -> list[TaskRecord]:
        return list(self._records.values())
