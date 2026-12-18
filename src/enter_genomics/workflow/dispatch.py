"""Explicit execution-mode dispatch preventing silent empirical-to-synthetic fallback (SHIELD-INV-030)."""

from __future__ import annotations

from enum import Enum
from typing import Any

from enter_genomics.integration import run_synthetic_engine_step


class ExecutionMode(str, Enum):
    SYNTHETIC_VALIDATION = "synthetic_validation"
    ABSTRACT_CONTRACT_VALIDATION = "abstract_contract_validation"
    EMPIRICAL_EXECUTION = "empirical_execution"
    EMPIRICAL = "empirical"  # Legacy alias for EMPIRICAL_EXECUTION
    REFERENCE_COMPARISON = "reference_comparison"
    EXPERIMENTAL_RESEARCH = "experimental_research"


SYNTHETIC_ALLOWED_MODES: frozenset[str] = frozenset({
    ExecutionMode.SYNTHETIC_VALIDATION.value,
    ExecutionMode.ABSTRACT_CONTRACT_VALIDATION.value,
})

EMPIRICAL_MODES: frozenset[str] = frozenset({
    ExecutionMode.EMPIRICAL.value,
    ExecutionMode.EMPIRICAL_EXECUTION.value,
    ExecutionMode.REFERENCE_COMPARISON.value,
})


class EmpiricalDispatchRefusedError(RuntimeError):
    """Raised when an empirical task lacks an empirical backend and refuses synthetic fallback."""


def is_empirical_mode(mode: str) -> bool:
    return str(mode).strip().lower() in EMPIRICAL_MODES


def is_synthetic_mode(mode: str) -> bool:
    return str(mode).strip().lower() in SYNTHETIC_ALLOWED_MODES


def dispatch_engine_task(
    *,
    mode: str,
    engine: str,
    task_id: str,
    study_id: str,
    rng: Any,
    empirical_runners: dict[str, Any] | None = None,
) -> tuple[Any, str]:
    """Dispatch a workflow task strictly according to execution mode.

    Returns ``(result, backend_kind)`` where ``backend_kind`` is either
    ``"empirical_backend"`` or ``"synthetic_validation_adapter"``.
    Raises ``EmpiricalDispatchRefusedError`` whenever an empirical mode is
    requested without an explicit registered empirical runner.
    """
    norm_mode = str(mode).strip().lower()
    if norm_mode in EMPIRICAL_MODES:
        runners = empirical_runners or {}
        runner = runners.get(task_id) or runners.get(engine)
        if runner is None:
            raise EmpiricalDispatchRefusedError(
                f"Task {task_id!r} (engine={engine!r}) requested mode={mode!r}, "
                "but no empirical backend runner is registered; silent dispatch to the "
                "synthetic validation adapter is prohibited (SHIELD-INV-030)."
            )
        return runner(engine=engine, task_id=task_id, study_id=study_id, rng=rng), "empirical_backend"

    if norm_mode in SYNTHETIC_ALLOWED_MODES:
        return run_synthetic_engine_step(engine, study_id, rng), "synthetic_validation_adapter"

    if norm_mode == ExecutionMode.EXPERIMENTAL_RESEARCH.value:
        raise EmpiricalDispatchRefusedError(
            f"Task {task_id!r} (engine={engine!r}) is marked experimental_research; "
            "executable estimator is unavailable and cannot silently fall back to synthetic output."
        )

    raise ValueError(f"Unsupported execution mode: {mode!r}")
