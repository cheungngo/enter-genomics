"""Versioned empirical execution request and resource policy contracts (EG-906, EG-911, EG-817)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ResourceAbstentionCode(str, Enum):
    TIME_BUDGET_EXCEEDED = "TIME_BUDGET_EXCEEDED"
    MEMORY_BUDGET_EXCEEDED = "MEMORY_BUDGET_EXCEEDED"
    SCHEDULING_INFEASIBLE = "SCHEDULING_INFEASIBLE"
    BACKEND_UNAVAILABLE = "BACKEND_UNAVAILABLE"
    RESOURCE_ESTIMATE_UNKNOWN = "RESOURCE_ESTIMATE_UNKNOWN"
    DEPENDENCY_BLOCKED = "DEPENDENCY_BLOCKED"


@dataclass(frozen=True)
class ResourcePolicy:
    """Explicit resource budget and abstention policy (EG-817)."""

    policy_id: str = "RES-DEFAULT-001"
    max_wall_seconds: float | None = None
    max_cpu_seconds: float | None = None
    max_memory_bytes: int | None = None
    max_parallel_tasks: int | None = 1
    max_retries: int = 0
    allow_checkpoint: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "max_wall_seconds": self.max_wall_seconds,
            "max_cpu_seconds": self.max_cpu_seconds,
            "max_memory_bytes": self.max_memory_bytes,
            "max_parallel_tasks": self.max_parallel_tasks,
            "max_retries": self.max_retries,
            "allow_checkpoint": self.allow_checkpoint,
        }


@dataclass(frozen=True)
class EngineExecutionRequest:
    """Explicit versioned contract passed to empirical engine backends (EG-906 / EG-911)."""

    study_id: str
    task_id: str
    engine_id: str
    method_id: str
    method_version: str
    execution_mode: str
    input_artifact_ids: tuple[str, ...]
    input_content_digests: tuple[str | None, ...]
    parameter_digest: str
    reference_digest: str | None = None
    random_stream_id: str = ""
    resource_policy_id: str = "RES-DEFAULT-001"
    contract_version: str = "3.1"

    def to_dict(self) -> dict[str, Any]:
        return {
            "study_id": self.study_id,
            "task_id": self.task_id,
            "engine_id": self.engine_id,
            "method_id": self.method_id,
            "method_version": self.method_version,
            "execution_mode": self.execution_mode,
            "input_artifact_ids": list(self.input_artifact_ids),
            "input_content_digests": list(self.input_content_digests),
            "parameter_digest": self.parameter_digest,
            "reference_digest": self.reference_digest,
            "random_stream_id": self.random_stream_id,
            "resource_policy_id": self.resource_policy_id,
            "contract_version": self.contract_version,
        }
