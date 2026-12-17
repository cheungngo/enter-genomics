"""Computational resource planner and content-addressed scientific cache (EG-031 / EG-032)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ExecutionBudget:
    max_memory_mb: int = 4096
    max_workers: int = 4
    gpu_allowed: bool = False
    temporary_storage_mb: int = 2048
    precision_policy: str = "float64"

    def to_dict(self) -> dict[str, Any]:
        return {
            "max_memory_mb": self.max_memory_mb,
            "max_workers": self.max_workers,
            "gpu_allowed": self.gpu_allowed,
            "temporary_storage_mb": self.temporary_storage_mb,
            "precision_policy": self.precision_policy,
        }


def compute_cache_key(
    *,
    input_digests: dict[str, str],
    variant_universe_hash: str,
    ld_certificate_hash: str | None,
    method_id: str,
    method_version: str,
    method_params: dict[str, Any],
    rng_stream_id: str,
    precision_policy: str = "float64",
) -> str:
    payload = {
        "input_digests": input_digests,
        "variant_universe_hash": variant_universe_hash,
        "ld_certificate_hash": ld_certificate_hash,
        "method_id": method_id,
        "method_version": method_version,
        "method_params": method_params,
        "rng_stream_id": rng_stream_id,
        "precision_policy": precision_policy,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()
