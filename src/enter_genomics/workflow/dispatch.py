"""Explicit execution-mode dispatch preventing silent empirical-to-synthetic fallback (SHIELD-INV-030, EG-906, EG-911)."""

from __future__ import annotations

import inspect
from enum import Enum
from typing import Any

from enter_genomics.contracts.execution import EngineExecutionRequest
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


class MethodIdentityMismatchError(RuntimeError):
    """Raised when an empirical backend returns a different method_id than requested (EG-911)."""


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
    execution_request: EngineExecutionRequest | None = None,
) -> tuple[Any, str]:
    """Dispatch a workflow task strictly according to execution mode (EG-906 / EG-911).

    Supports both versioned ``runner(request=..., rng=...)`` backends and legacy
    ``runner(engine=..., task_id=..., study_id=..., rng=...)`` callables.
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
        sig = inspect.signature(runner)
        if "request" in sig.parameters and execution_request is not None:
            result = runner(request=execution_request, rng=rng)
        else:
            result = runner(engine=engine, task_id=task_id, study_id=study_id, rng=rng)

        # EG-911: Verify returned method_id matches requested method_id when explicitly specified
        if execution_request is not None and execution_request.method_id and hasattr(result, "method_id"):
            returned_mid = str(getattr(result, "method_id", ""))
            if returned_mid and returned_mid != execution_request.method_id:
                raise MethodIdentityMismatchError(
                    f"Task {task_id!r} requested method_id={execution_request.method_id!r}, "
                    f"but empirical backend returned {returned_mid!r} (EG-911)."
                )
        return result, "empirical_backend"

    if norm_mode in SYNTHETIC_ALLOWED_MODES:
        return run_synthetic_engine_step(engine, study_id, rng), "synthetic_validation_adapter"

    if norm_mode == ExecutionMode.EXPERIMENTAL_RESEARCH.value:
        raise EmpiricalDispatchRefusedError(
            f"Task {task_id!r} (engine={engine!r}) is marked experimental_research; "
            "executable estimator is unavailable and cannot silently fall back to synthetic output."
        )

    raise ValueError(f"Unsupported execution mode: {mode!r}")
