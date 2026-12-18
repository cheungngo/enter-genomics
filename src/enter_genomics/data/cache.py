"""Content-addressed empirical cache keys and acceptance validation (PLAN-014 / Section 6.2).

Replaces fragile ``filename + file_size`` cache signatures with a cryptographic
SHA-256 digest over content, parser version, schema version, analysis parameters,
genome build, annotation digest, and method version.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Mapping

from enter_genomics.contracts.guards import ScientificInvariantError


@dataclass(frozen=True)
class ContentAddressedCacheKey:
    input_content_digest: str
    parser_version: str
    schema_version: str
    analysis_parameters: Mapping[str, Any]
    genome_build: str
    annotation_digest: str
    method_version: str

    def digest(self) -> str:
        payload = {
            "input_content_digest": self.input_content_digest,
            "parser_version": self.parser_version,
            "schema_version": self.schema_version,
            "analysis_parameters": dict(self.analysis_parameters),
            "genome_build": self.genome_build,
            "annotation_digest": self.annotation_digest,
            "method_version": self.method_version,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def compute_cache_key(
    *,
    input_content_digest: str,
    parser_version: str,
    schema_version: str,
    analysis_parameters: Mapping[str, Any],
    genome_build: str,
    annotation_digest: str,
    method_version: str,
) -> str:
    """Compute a deterministic content-addressed SHA-256 cache key."""
    if not input_content_digest.strip() or not genome_build.strip():
        raise ScientificInvariantError("CACHE-001", "compute_cache_key requires non-empty input_content_digest and genome_build.")
    return ContentAddressedCacheKey(
        input_content_digest=input_content_digest,
        parser_version=parser_version,
        schema_version=schema_version,
        analysis_parameters=analysis_parameters,
        genome_build=genome_build,
        annotation_digest=annotation_digest,
        method_version=method_version,
    ).digest()


def validate_cache_entry(
    entry: Mapping[str, Any],
    *,
    expected_key: str,
    expected_genome_build: str,
    required_columns: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Validate cache acceptance conditions before permitting cross-study reuse."""
    reasons: list[str] = []
    if entry.get("cache_key") != expected_key:
        reasons.append("cache_key_mismatch")
    if entry.get("stream_complete") is not True:
        reasons.append("incomplete_compression_stream")
    if entry.get("schema_valid") is not True:
        reasons.append("schema_invalid")
    if entry.get("genome_build") != expected_genome_build:
        reasons.append(f"genome_build_mismatch:{entry.get('genome_build')}!={expected_genome_build}")
    cols = set(entry.get("columns", ()))
    missing_cols = [c for c in required_columns if c not in cols]
    if missing_cols:
        reasons.append(f"missing_columns:{','.join(missing_cols)}")
    return {"accepted": len(reasons) == 0, "reasons": reasons}
