"""MR-101: Canonical GWAS / molecular summary-statistic schema and validation checks."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from enter_mr.numerical.linalg import canonical_sha256

VALID_BASES: frozenset[str] = frozenset({"A", "C", "G", "T"})


@dataclass(frozen=True)
class VariantIdentity:
    genome_build: str
    chromosome: str
    position: int
    reference_allele: str
    alternate_allele: str
    rsid: str = ""

    def __post_init__(self) -> None:
        if not self.genome_build:
            raise ValueError("VariantIdentity requires explicit genome_build.")
        if self.position <= 0:
            raise ValueError(f"Variant position must be positive, got {self.position}")
        if not self.reference_allele or not self.alternate_allele:
            raise ValueError("VariantIdentity requires non-empty reference and alternate alleles.")
        if self.reference_allele.upper() == self.alternate_allele.upper():
            raise ValueError("Reference and alternate alleles cannot be identical.")

    @property
    def canonical_key(self) -> str:
        a1, a2 = sorted((self.reference_allele.upper(), self.alternate_allele.upper()))
        return f"{self.genome_build}:{self.chromosome}:{self.position}:{a1}:{a2}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "genome_build": self.genome_build,
            "chromosome": self.chromosome,
            "position": self.position,
            "reference_allele": self.reference_allele.upper(),
            "alternate_allele": self.alternate_allele.upper(),
            "rsid": self.rsid,
        }


@dataclass(frozen=True)
class AssociationRecord:
    variant: VariantIdentity
    effect_allele: str
    other_allele: str
    beta: float
    standard_error: float
    effect_allele_frequency: float | None = None
    p_value: float | None = None
    log_p_value: float | None = None
    sample_size: int | None = None
    locus_id: str | None = None

    def __post_init__(self) -> None:
        ea = self.effect_allele.upper()
        oa = self.other_allele.upper()
        if not ea or not oa or ea == oa:
            raise ValueError("effect_allele and other_allele must be non-empty and distinct.")
        if not math.isfinite(self.beta):
            raise ValueError(f"Non-finite beta for variant {self.variant.rsid or self.variant.canonical_key}")
        if not math.isfinite(self.standard_error) or self.standard_error <= 0.0:
            raise ValueError(
                f"standard_error must be finite and strictly positive, got {self.standard_error}"
            )
        if self.effect_allele_frequency is not None and not (0.0 < self.effect_allele_frequency < 1.0):
            raise ValueError(f"effect_allele_frequency must lie in (0, 1), got {self.effect_allele_frequency}")
        if self.p_value is not None and not (0.0 <= self.p_value <= 1.0):
            raise ValueError(f"p_value must lie in [0, 1], got {self.p_value}")
        if self.sample_size is not None and self.sample_size <= 0:
            raise ValueError(f"sample_size must be positive, got {self.sample_size}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "variant": self.variant.to_dict(),
            "effect_allele": self.effect_allele.upper(),
            "other_allele": self.other_allele.upper(),
            "beta": self.beta,
            "standard_error": self.standard_error,
            "effect_allele_frequency": self.effect_allele_frequency,
            "p_value": self.p_value,
            "log_p_value": self.log_p_value,
            "sample_size": self.sample_size,
            "locus_id": self.locus_id,
        }


@dataclass(frozen=True)
class StudyMetadata:
    trait_id: str
    cohort_id: str
    ancestry: str
    effect_scale: str
    phenotype_definition: str = ""
    case_count: int | None = None
    control_count: int | None = None
    covariates: tuple[str, ...] = ()
    source_digest: str = ""

    def __post_init__(self) -> None:
        if not self.trait_id or not self.cohort_id:
            raise ValueError("StudyMetadata requires non-empty trait_id and cohort_id.")
        if self.effect_scale.lower() in ("or", "odds_ratio"):
            raise ValueError(
                "Odds ratios must be converted to log odds ratios before ingestion (MR-101)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "trait_id": self.trait_id,
            "cohort_id": self.cohort_id,
            "ancestry": self.ancestry,
            "effect_scale": self.effect_scale,
            "phenotype_definition": self.phenotype_definition,
            "case_count": self.case_count,
            "control_count": self.control_count,
            "covariates": list(self.covariates),
            "source_digest": self.source_digest,
        }


@dataclass(frozen=True)
class InputCertificate:
    trait_id: str
    cohort_id: str
    genome_build: str
    n_records: int
    content_digest: str
    warnings: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "trait_id": self.trait_id,
            "cohort_id": self.cohort_id,
            "genome_build": self.genome_build,
            "n_records": self.n_records,
            "content_digest": self.content_digest,
            "warnings": list(self.warnings),
        }


@dataclass(frozen=True)
class SumstatsTable:
    metadata: StudyMetadata
    records: tuple[AssociationRecord, ...] = field(default_factory=tuple)

    def validate(self) -> InputCertificate:
        if len(self.records) == 0:
            raise ValueError(f"SumstatsTable for {self.metadata.trait_id} has zero records.")
        builds = {r.variant.genome_build for r in self.records}
        if len(builds) > 1:
            raise ValueError(f"Mixed genome builds detected in {self.metadata.trait_id}: {sorted(builds)}")
        seen: dict[str, AssociationRecord] = {}
        for rec in self.records:
            key = rec.variant.canonical_key
            if key in seen:
                raise ValueError(f"Duplicate or conflicting variant observation detected: {key}")
            seen[key] = rec
        build = next(iter(builds))
        digest = canonical_sha256([r.to_dict() for r in self.records])
        return InputCertificate(
            trait_id=self.metadata.trait_id,
            cohort_id=self.metadata.cohort_id,
            genome_build=build,
            n_records=len(self.records),
            content_digest=digest,
        )

    def by_key(self) -> dict[str, AssociationRecord]:
        return {r.variant.canonical_key: r for r in self.records}
