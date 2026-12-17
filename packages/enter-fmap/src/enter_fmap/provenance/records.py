"""Deterministic provenance hashing and duplicate-evidence non-inflation (FMAP-INV-008, FMAP-B008)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from typing import Any


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return sha256_bytes(canonical.encode("utf-8"))


def count_independent_evidence(source_ids: Sequence[str]) -> dict[str, Any]:
    """Count distinct evidence sources so duplicated records never inflate independent evidence counts."""
    raw = [str(s).strip() for s in source_ids if str(s).strip()]
    unique = tuple(dict.fromkeys(raw))
    return {
        "raw_record_count": len(raw),
        "independent_source_count": len(unique),
        "duplicate_count": len(raw) - len(unique),
        "unique_sources": list(unique),
    }
