"""Observation Certificates, Temporal Identification, Ancestry Transfer & Representation Sensitivity (Sections 10-11)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class TemporalDesignKind(str, Enum):
    CHRONOLOGICAL_AGE = "CHRONOLOGICAL_AGE"
    CROSS_SECTIONAL_DISEASE_SEVERITY = "CROSS_SECTIONAL_DISEASE_SEVERITY"
    PSEUDOTIME = "PSEUDOTIME"
    PSEUDOPROGRESSION = "PSEUDOPROGRESSION"
    LONGITUDINAL_MEASUREMENT = "LONGITUDINAL_MEASUREMENT"
    SURVIVAL_TIME = "SURVIVAL_TIME"
    LIFETIME_GENETIC_EXPOSURE = "LIFETIME_GENETIC_EXPOSURE"
    PHARMACOLOGICAL_EXPOSURE = "PHARMACOLOGICAL_EXPOSURE"


class RepresentationSensitivityClass(str, Enum):
    ROBUST_ACROSS_PRESPECIFIED_REPRESENTATIONS = "ROBUST_ACROSS_PRESPECIFIED_REPRESENTATIONS"
    DIRECTION_STABLE_MAGNITUDE_UNSTABLE = "DIRECTION_STABLE_MAGNITUDE_UNSTABLE"
    REPRESENTATION_DEPENDENT = "REPRESENTATION_DEPENDENT"
    SIGN_UNSTABLE = "SIGN_UNSTABLE"
    INSUFFICIENT_COMMON_SUPPORT = "INSUFFICIENT_COMMON_SUPPORT"
    NOT_EVALUABLE = "NOT_EVALUABLE"


@dataclass(frozen=True)
class ObservationCertificate:
    """Explicit observation map X --(O)--> Y preventing transcript/severity conflation."""

    latent_target: str
    observed_entity: str
    measurement_platform: str
    observation_unit: str
    independence_unit: str
    sampling_design: TemporalDesignKind
    spatial_coverage: float | None = None
    functional_activity_measured: bool = False
    longitudinal_change_measured: bool = False
    interpretation_limit: str = "TRANSCRIPT_ASSOCIATION"
    bar_increment: int = BAR_INCREMENT

    @property
    def longitudinal_claim_permitted(self) -> bool:
        return (
            self.longitudinal_change_measured
            and self.sampling_design == TemporalDesignKind.LONGITUDINAL_MEASUREMENT
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "latent_target": self.latent_target,
            "observed_entity": self.observed_entity,
            "measurement_platform": self.measurement_platform,
            "observation_unit": self.observation_unit,
            "independence_unit": self.independence_unit,
            "sampling_design": self.sampling_design.value,
            "spatial_coverage": self.spatial_coverage,
            "functional_activity_measured": self.functional_activity_measured,
            "longitudinal_change_measured": self.longitudinal_change_measured,
            "longitudinal_claim_permitted": self.longitudinal_claim_permitted,
            "interpretation_limit": self.interpretation_limit,
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True)
class AncestryTransferCertificate:
    """Standardized ENTER-SHIELD ancestry transferability audit."""

    exposure: str
    exposure_population: str
    outcome_population: str
    ld_population: str
    qtl_transfer_verified: bool
    phenotype_equivalence: bool
    transfer_status: str
    replication_status: str
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "exposure": self.exposure,
            "exposure_population": self.exposure_population,
            "outcome_population": self.outcome_population,
            "ld_population": self.ld_population,
            "qtl_transfer_verified": self.qtl_transfer_verified,
            "phenotype_equivalence": self.phenotype_equivalence,
            "transfer_status": self.transfer_status,
            "replication_status": self.replication_status,
            "bar_increment": self.bar_increment,
        }
