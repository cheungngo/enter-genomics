"""Empirical acquisition integrity, gzip stream completeness, and GWAS assembly certificates (PLAN-015 / Section 6.3)."""

from __future__ import annotations

import gzip
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from enter_genomics.version import __version__

HONEST_USER_AGENT: str = f"ENTER-Genomics/{__version__} (+https://github.com/cheungngo/enter-genomics)"

AUTOSOMAL_CHROMOSOMES: frozenset[str] = frozenset(str(c) for c in range(1, 23))


@dataclass(frozen=True)
class GwasIntegrityCertificate:
    dataset_id: str
    genome_build: str
    content_sha256: str
    stream_complete: bool
    observed_chromosomes: tuple[str, ...]
    missing_autosomes: tuple[str, ...]
    has_chr_x: bool
    n_variants: int
    valid: bool
    failure_reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "genome_build": self.genome_build,
            "content_sha256": self.content_sha256,
            "stream_complete": self.stream_complete,
            "observed_chromosomes": list(self.observed_chromosomes),
            "missing_autosomes": list(self.missing_autosomes),
            "has_chr_x": self.has_chr_x,
            "n_variants": self.n_variants,
            "valid": self.valid,
            "failure_reasons": list(self.failure_reasons),
        }


def verify_gzip_completeness(path: Path) -> tuple[bool, str]:
    """Verify a gzip archive reads cleanly to EOF without truncation (catches Study D Sliz 2021 EOF)."""
    h = hashlib.sha256()
    try:
        with path.open("rb") as raw_f:
            for chunk in iter(lambda: raw_f.read(65536), b""):
                h.update(chunk)
        with gzip.open(path, "rb") as gz:
            while gz.read(65536):
                pass
        return True, h.hexdigest()
    except (EOFError, OSError, gzip.BadGzipFile):
        return False, h.hexdigest()


def verify_gwas_chromosomes(
    *,
    dataset_id: str,
    genome_build: str,
    chromosomes: Iterable[str | int],
    n_variants: int,
    content_sha256: str = "",
    stream_complete: bool = True,
    require_all_autosomes: bool = True,
) -> GwasIntegrityCertificate:
    """Certify GWAS chromosome coverage and stream integrity (catches missing chr 18-22 / missing chrX)."""
    norm = {str(c).upper().replace("CHR", "").strip() for c in chromosomes}
    missing_auto = tuple(sorted(AUTOSOMAL_CHROMOSOMES - norm, key=lambda x: int(x)))
    has_x = "X" in norm or "23" in norm
    reasons: list[str] = []
    if not stream_complete:
        reasons.append("TRUNCATED_INPUT: gzip or file stream failed EOF verification.")
    if require_all_autosomes and missing_auto:
        reasons.append(f"INSUFFICIENT_COVERAGE: missing autosomal chromosomes {list(missing_auto)}.")
    if n_variants <= 0:
        reasons.append("INSUFFICIENT_VARIANTS: n_variants must be > 0.")

    return GwasIntegrityCertificate(
        dataset_id=dataset_id,
        genome_build=genome_build,
        content_sha256=content_sha256,
        stream_complete=stream_complete,
        observed_chromosomes=tuple(sorted(norm)),
        missing_autosomes=missing_auto,
        has_chr_x=has_x,
        n_variants=int(n_variants),
        valid=len(reasons) == 0,
        failure_reasons=tuple(reasons),
    )
