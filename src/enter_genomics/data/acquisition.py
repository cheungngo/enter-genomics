"""Unified Accession-Driven Acquisition State Machine & Content-Addressed Cache (ENTER-SIS 4.0 / Section 5.3)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.version import BAR_INCREMENT


class AcquisitionState(str, Enum):
    DECLARED = "DECLARED"
    SOURCE_DISCOVERED = "SOURCE_DISCOVERED"
    ACCESS_AUTHORIZED = "ACCESS_AUTHORIZED"
    DOWNLOADED = "DOWNLOADED"
    CONTENT_VERIFIED = "CONTENT_VERIFIED"
    SCHEMA_VERIFIED = "SCHEMA_VERIFIED"
    SCIENTIFIC_IDENTITY_VERIFIED = "SCIENTIFIC_IDENTITY_VERIFIED"
    READY = "READY"
    FAILED = "FAILED"


class AcquisitionFailureCode(str, Enum):
    NETWORK_TIMEOUT = "NETWORK_TIMEOUT"
    HTTP_ERROR = "HTTP_ERROR"
    ACCESS_RESTRICTED = "ACCESS_RESTRICTED"
    HTML_ERROR_DOCUMENT = "HTML_ERROR_DOCUMENT"
    ARCHIVE_CORRUPT = "ARCHIVE_CORRUPT"
    CHECKSUM_MISMATCH = "CHECKSUM_MISMATCH"
    SCHEMA_MISMATCH = "SCHEMA_MISMATCH"
    WRONG_GENOME_BUILD = "WRONG_GENOME_BUILD"
    WRONG_PHENOTYPE = "WRONG_PHENOTYPE"
    PARTIAL_COVERAGE = "PARTIAL_COVERAGE"
    EMPTY_DATASET = "EMPTY_DATASET"


def compute_content_cache_key(
    *,
    source_digest: str,
    dataset_release: str,
    schema_version: str,
    genome_build: str,
    parameters: Mapping[str, Any],
    software_version: str,
) -> str:
    """Compute content-addressed cache key H(source, release, schema, build, params, software)."""
    payload = {
        "source_digest": source_digest,
        "dataset_release": dataset_release,
        "schema_version": schema_version,
        "genome_build": genome_build,
        "parameters": dict(parameters),
        "software_version": software_version,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def detect_html_masquerade(raw_bytes: bytes) -> bool:
    """Detect HTML error/login pages masquerading as TAR/GZIP/tabular archives."""
    head = raw_bytes[:512].lstrip().lower()
    return head.startswith(b"<!doctype html") or head.startswith(b"<html") or b"<title>" in head


@dataclass(frozen=True)
class AcquisitionRecord:
    dataset_id: str
    accession: str
    state: AcquisitionState
    failure_code: AcquisitionFailureCode | None = None
    failure_detail: str = ""
    cache_key: str | None = None
    verified_files: tuple[str, ...] = ()
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "accession": self.accession,
            "state": self.state.value,
            "failure_code": self.failure_code.value if self.failure_code else None,
            "failure_detail": self.failure_detail,
            "cache_key": self.cache_key,
            "verified_files": list(self.verified_files),
            "bar_increment": self.bar_increment,
        }


def verify_downloaded_artifact(
    *,
    dataset_id: str,
    accession: str,
    raw_bytes: bytes,
    expected_sha256: str | None = None,
    expected_build: str | None = None,
    observed_build: str | None = None,
    expected_columns: Sequence[str] = (),
    observed_columns: Sequence[str] = (),
    dataset_release: str = "1.0",
    schema_version: str = "4.0",
    software_version: str = "0.4.0",
) -> AcquisitionRecord:
    """Run deterministic content, build, and schema verification through the acquisition state machine."""
    if not raw_bytes:
        return AcquisitionRecord(
            dataset_id=dataset_id,
            accession=accession,
            state=AcquisitionState.FAILED,
            failure_code=AcquisitionFailureCode.EMPTY_DATASET,
            failure_detail="Downloaded artifact is 0 bytes.",
        )

    if detect_html_masquerade(raw_bytes):
        return AcquisitionRecord(
            dataset_id=dataset_id,
            accession=accession,
            state=AcquisitionState.FAILED,
            failure_code=AcquisitionFailureCode.HTML_ERROR_DOCUMENT,
            failure_detail="Payload begins with HTML markup instead of expected genomic archive/table.",
        )

    digest = hashlib.sha256(raw_bytes).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        return AcquisitionRecord(
            dataset_id=dataset_id,
            accession=accession,
            state=AcquisitionState.FAILED,
            failure_code=AcquisitionFailureCode.CHECKSUM_MISMATCH,
            failure_detail=f"Expected SHA-256 {expected_sha256}, got {digest}.",
        )

    if expected_build and observed_build and expected_build.upper() != observed_build.upper():
        return AcquisitionRecord(
            dataset_id=dataset_id,
            accession=accession,
            state=AcquisitionState.FAILED,
            failure_code=AcquisitionFailureCode.WRONG_GENOME_BUILD,
            failure_detail=f"Expected genome build {expected_build}, observed {observed_build}.",
        )

    missing_cols = [c for c in expected_columns if c not in set(observed_columns)]
    if missing_cols:
        return AcquisitionRecord(
            dataset_id=dataset_id,
            accession=accession,
            state=AcquisitionState.FAILED,
            failure_code=AcquisitionFailureCode.SCHEMA_MISMATCH,
            failure_detail=f"Missing required columns: {missing_cols}",
        )

    cache_key = compute_content_cache_key(
        source_digest=digest,
        dataset_release=dataset_release,
        schema_version=schema_version,
        genome_build=observed_build or expected_build or "UNKNOWN",
        parameters={},
        software_version=software_version,
    )
    return AcquisitionRecord(
        dataset_id=dataset_id,
        accession=accession,
        state=AcquisitionState.READY,
        cache_key=cache_key,
    )


# Accession-driven GEO supplementary registry (avoids filename guessing like GSE220442_RAW.tar)
GEO_SUPPLEMENTARY_MANIFEST: Mapping[str, dict[str, Any]] = {
    "GSE220442": {
        "accession": "GSE220442",
        "supplementary_files": (
            "GSE220442_counts_and_images.tar.gz",
            "GSE220442_metadata.csv.gz",
        ),
        "n_samples": 6,
        "design_note": "3 AD and 3 control human spatial samples; resolve metadata from GEO table, never filename substrings.",
    },
}


def resolve_geo_supplementary_files(accession: str) -> dict[str, Any]:
    """Return official accession-resolved supplementary file list rather than guessing *_RAW.tar."""
    acc = accession.strip().upper()
    if acc in GEO_SUPPLEMENTARY_MANIFEST:
        return dict(GEO_SUPPLEMENTARY_MANIFEST[acc])
    return {
        "accession": acc,
        "supplementary_files": (),
        "status": "ACCESSION_METADATA_REQUIRED",
    }
