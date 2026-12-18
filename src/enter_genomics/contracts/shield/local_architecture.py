"""SHIELD-R1 Spectator-LAVA local genetic architecture, denominator, and external-dependence contracts."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.version import BAR_INCREMENT


class SpectatorStatus(str, Enum):
    EXTENDED_DEPENDENCE_ASSESSED = "EXTENDED_DEPENDENCE_ASSESSED"
    EXTERNAL_INFORMATION_UNAVAILABLE = "EXTERNAL_INFORMATION_UNAVAILABLE"
    LONG_RANGE_DEPENDENCE_SENSITIVE = "LONG_RANGE_DEPENDENCE_SENSITIVE"
    LOCAL_MODEL_DISCREPANCY = "LOCAL_MODEL_DISCREPANCY"
    REFERENCE_MODEL_SENSITIVE = "REFERENCE_MODEL_SENSITIVE"
    ASSORTATIVE_MATING_COMPATIBLE = "ASSORTATIVE_MATING_COMPATIBLE"
    ASSORTATIVE_MATING_NOT_IDENTIFIED = "ASSORTATIVE_MATING_NOT_IDENTIFIED"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass(frozen=True, slots=True)
class SpectatorDependenceAssessment:
    region_id: str
    local_observation_identity: str
    extended_observation_identity: str | None
    external_information_available: bool
    status: SpectatorStatus
    alternative_explanations: tuple[str, ...] = (
        "population_structure",
        "incomplete_reference_representation",
        "sample_overlap",
        "model_misspecification",
    )
    assortative_mating_identified: bool = False
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0.")
        if not self.external_information_available and self.status == SpectatorStatus.EXTENDED_DEPENDENCE_ASSESSED:
            raise ValueError("Cannot mark EXTENDED_DEPENDENCE_ASSESSED when external information is unavailable.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/SpectatorDependenceAssessmentV1",
            "region_id": self.region_id,
            "local_observation_identity": self.local_observation_identity,
            "extended_observation_identity": self.extended_observation_identity,
            "external_information_available": self.external_information_available,
            "status": self.status.value,
            "alternative_explanations": list(self.alternative_explanations),
            "assortative_mating_identified": self.assortative_mating_identified,
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class DistributionSensitivityAudit:
    assumed_distribution_family: str
    alternative_distribution_family: str
    matched_properties: tuple[str, ...]
    unmatched_properties: tuple[str, ...]
    target_statistic: str
    latent_tv_distance: float | None = None
    statistic_sensitivity_assessed: bool = False
    limitations: tuple[str, ...] = ()
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/DistributionSensitivityAuditV1",
            "assumed_distribution_family": self.assumed_distribution_family,
            "alternative_distribution_family": self.alternative_distribution_family,
            "matched_properties": list(self.matched_properties),
            "unmatched_properties": list(self.unmatched_properties),
            "target_statistic": self.target_statistic,
            "latent_tv_distance": self.latent_tv_distance,
            "statistic_sensitivity_assessed": self.statistic_sensitivity_assessed,
            "limitations": list(self.limitations),
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class LocalGeneticArchitectureEvidenceV1:
    region_id: str
    trait_a: str
    trait_b: str
    estimand_identity: str
    statistical_model_family: str
    reference_identity: str
    local_variance_a: Lifted[float]
    local_variance_b: Lifted[float]
    local_genetic_covariance: Lifted[float]
    local_genetic_correlation: Lifted[float]
    denominator_status: str
    out_of_range_warning: bool = False
    spectator_assessment: SpectatorDependenceAssessment | None = None
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0.")
        if self.experimental and self.promotable:
            raise ValueError("Experimental Spectator-LAVA evidence cannot be promotable (ADR-005).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/LocalGeneticArchitectureEvidenceV1",
            "research_id": "SHIELD-R1",
            "region_id": self.region_id,
            "trait_a": self.trait_a,
            "trait_b": self.trait_b,
            "estimand_identity": self.estimand_identity,
            "statistical_model_family": self.statistical_model_family,
            "reference_identity": self.reference_identity,
            "local_variance_a": self.local_variance_a.to_dict(),
            "local_variance_b": self.local_variance_b.to_dict(),
            "local_genetic_covariance": self.local_genetic_covariance.to_dict(),
            "local_genetic_correlation": self.local_genetic_correlation.to_dict(),
            "denominator_status": self.denominator_status,
            "out_of_range_warning": self.out_of_range_warning,
            "spectator_assessment": self.spectator_assessment.to_dict() if self.spectator_assessment else None,
            "governance": {
                "experimental": self.experimental,
                "promotable": self.promotable,
                "bar_increment": self.bar_increment,
            },
        }


def assess_local_correlation(
    *,
    region_id: str,
    trait_a: str,
    trait_b: str,
    h2_a: float | None,
    h2_b: float | None,
    cov_g: float | None,
    reference_identity: str,
    min_positive_variance: float = 1e-12,
    estimand_identity: str = "local_genetic_architecture",
    statistical_model_family: str = "contract_assessment_only",
) -> LocalGeneticArchitectureEvidenceV1:
    """Separate local covariance from correlation; never substitute zero or clip raw estimates."""
    var_a = (
        Lifted.observed(float(h2_a))
        if h2_a is not None and math.isfinite(h2_a)
        else Lifted.missing(MissingReason.INPUT_MISSING, source_engine="enter-ldsc", operation_id="spectator_lava.h2_a")
    )
    var_b = (
        Lifted.observed(float(h2_b))
        if h2_b is not None and math.isfinite(h2_b)
        else Lifted.missing(MissingReason.INPUT_MISSING, source_engine="enter-ldsc", operation_id="spectator_lava.h2_b")
    )
    cov = (
        Lifted.observed(float(cov_g))
        if cov_g is not None and math.isfinite(cov_g)
        else Lifted.missing(MissingReason.INPUT_MISSING, source_engine="enter-ldsc", operation_id="spectator_lava.cov_g")
    )

    if var_a.is_missing or var_b.is_missing or cov.is_missing:
        denom_status = "LOCAL_VARIANCE_UNRESOLVED"
        rg = Lifted.missing(
            MissingReason.INSUFFICIENT_INFORMATION,
            source_engine="enter-ldsc",
            operation_id="spectator_lava.rg",
            detail="One or more local variance or covariance components unavailable.",
        )
        return LocalGeneticArchitectureEvidenceV1(
            region_id=region_id,
            trait_a=trait_a,
            trait_b=trait_b,
            estimand_identity=estimand_identity,
            statistical_model_family=statistical_model_family,
            reference_identity=reference_identity,
            local_variance_a=var_a,
            local_variance_b=var_b,
            local_genetic_covariance=cov,
            local_genetic_correlation=rg,
            denominator_status=denom_status,
            out_of_range_warning=False,
        )

    va = var_a.unwrap()
    vb = var_b.unwrap()
    if va <= min_positive_variance or vb <= min_positive_variance:
        denom_status = "LOCAL_CORRELATION_UNAVAILABLE"
        rg = Lifted.missing(
            MissingReason.INSUFFICIENT_INFORMATION,
            source_engine="enter-ldsc",
            operation_id="spectator_lava.rg",
            detail=f"Non-positive or weakly identified variance denominator (h2_a={va}, h2_b={vb}).",
        )
        return LocalGeneticArchitectureEvidenceV1(
            region_id=region_id,
            trait_a=trait_a,
            trait_b=trait_b,
            estimand_identity=estimand_identity,
            statistical_model_family=statistical_model_family,
            reference_identity=reference_identity,
            local_variance_a=var_a,
            local_variance_b=var_b,
            local_genetic_covariance=cov,
            local_genetic_correlation=rg,
            denominator_status=denom_status,
            out_of_range_warning=False,
        )

    raw_rg = cov.unwrap() / math.sqrt(va * vb)
    out_of_range = abs(raw_rg) > 1.0
    return LocalGeneticArchitectureEvidenceV1(
        region_id=region_id,
        trait_a=trait_a,
        trait_b=trait_b,
        estimand_identity=estimand_identity,
        statistical_model_family=statistical_model_family,
        reference_identity=reference_identity,
        local_variance_a=var_a,
        local_variance_b=var_b,
        local_genetic_covariance=cov,
        local_genetic_correlation=Lifted.observed(raw_rg),  # Preserve raw estimate without clipping
        denominator_status="DENOMINATOR_POSITIVE_WITHIN_MODEL",
        out_of_range_warning=out_of_range,
    )
