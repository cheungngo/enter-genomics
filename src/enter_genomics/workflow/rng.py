"""Deterministic named RNG streams invariant to worker scheduling (EG-033 / EG-MT-010)."""

from __future__ import annotations

import hashlib
import numpy as np


def named_rng(
    *,
    study_id: str,
    question_id: str = "Q1",
    engine_id: str = "core",
    method_id: str = "default",
    scenario_id: str = "primary",
    replication_id: str = "0",
    operation_id: str = "op0",
    master_seed: int = 2026,
) -> np.random.Generator:
    key = "|".join([
        str(master_seed), study_id, question_id, engine_id, method_id, scenario_id, replication_id, operation_id
    ])
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    seed_int = int.from_bytes(digest[:16], "little")
    return np.random.default_rng(seed_int)
