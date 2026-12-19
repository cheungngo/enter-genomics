"""Phenotype compatibility contracts and allele-frequency semantics (ENTER-SIS 4.0)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.version import BAR_INCREMENT


class PhenotypeCompatibility(str, Enum):
    SAME_PHENOTYPE_SAME_SCALE = "SAME_PHENOTYPE_SAME_SCALE"
    SAME_PHENOTYPE_TRANSFORMABLE_SCALE = "SAME_PHENOTYPE_TRANSFORMABLE_SCALE"
    RELATED_PHENOTYPE = "RELATED_PHENOTYPE"
    SURROGATE_PHENOTYPE = "SURROGATE_PHENOTYPE"
    MECHANISTIC_INTERMEDIATE = "MECHANISTIC_INTERMEDIATE"
    NONCOMPARABLE = "NONCOMPARABLE"
    UNKNOWN = "UNKNOWN"


_META_ANALYSIS_ALLOWED = frozenset({
    PhenotypeCompatibility.SAME_PHENOTYPE_SAME_SCALE,
    PhenotypeCompatibility.SAME_PHENOTYPE_TRANSFORMABLE_SCALE,
})


@dataclass(frozen=True)
class PhenotypeCompatibilityContract:
    phenotype_a: str
    unit_a: str
    phenotype_b: str
    unit_b: str
    compatibility: PhenotypeCompatibility
    rationale: str
    bar_increment: int = BAR_INCREMENT

    @property
    def meta_analysis_permitted(self) -> bool:
        return self.compatibility in _META_ANALYSIS_ALLOWED

    @property
    def cochran_q_permitted(self) -> bool:
        return self.compatibility in _META_ANALYSIS_ALLOWED

    def to_dict(self) -> dict[str, Any]:
        return {
            "phenotype_a": self.phenotype_a,
            "unit_a": self.unit_a,
            "phenotype_b": self.phenotype_b,
            "unit_b": self.unit_b,
            "compatibility": self.compatibility.value,
            "meta_analysis_permitted": self.meta_analysis_permitted,
            "cochran_q_permitted": self.cochran_q_permitted,
            "rationale": self.rationale,
            "bar_increment": self.bar_increment,
        }


def require_comparable_for_meta_analysis(contract: PhenotypeCompatibilityContract) -> None:
    """Permit numerical meta-analysis / Cochran's Q only when estimands have compatible units."""
    if not contract.meta_analysis_permitted:
        raise ScientificInvariantError("PHENOTYPE_COMPATIBILITY_VIOLATION", 
            f"Numerical meta-analysis / Cochran's Q blocked between '{contract.phenotype_a}' ({contract.unit_a}) "
            f"and '{contract.phenotype_b}' ({contract.unit_b}): compatibility={contract.compatibility.value}. "
            "Report directional consistency descriptively instead."
        )


@dataclass(frozen=True)
class AlleleFrequencyRecord:
    """Strict separation between EAF and MAF (MAF != EAF unless minor allele identity is verified)."""

    effect_allele: str
    other_allele: str
    effect_allele_frequency: Lifted[float]
    minor_allele_frequency: Lifted[float]
    minor_allele_identity: str | None = None
    frequency_population: str = "UNKNOWN"

    def resolve_eaf(self) -> Lifted[float]:
        """Return EAF only if directly observed or provably derivable from minor_allele_identity."""
        if self.effect_allele_frequency.is_observed:
            return self.effect_allele_frequency
        if self.minor_allele_frequency.is_observed and self.minor_allele_identity is not None:
            maf = float(self.minor_allele_frequency.unwrap())
            if self.minor_allele_identity.upper() == self.effect_allele.upper():
                return Lifted.observed(maf)
            if self.minor_allele_identity.upper() == self.other_allele.upper():
                return Lifted.observed(1.0 - maf)
        return Lifted.missing(
            MissingReason.INPUT_MISSING,
            detail="EAF cannot be inferred from MAF without explicit minor_allele_identity matching effect/other allele.",
        )
