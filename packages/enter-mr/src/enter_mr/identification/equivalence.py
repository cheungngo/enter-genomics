"""MR-303, MR-427, MR-436 & MR-437 (ECEC): Observational equivalence audit and constructive EquivalenceWitness."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np


class DiagnosticStatus(str, Enum):
    """MR-427: Never collapse an unavailable or unexecuted diagnostic into a negative finding."""

    DETECTED = "detected"
    NOT_DETECTED = "not_detected"
    NOT_RUN = "not_run"
    UNAVAILABLE = "unavailable"
    INCONCLUSIVE = "inconclusive"


class CompetingModel(str, Enum):
    M0_NO_CAUSAL_EFFECT = "M0_no_causal_exposure_effect"
    M1_EXPOSURE_CAUSES_OUTCOME = "M1_exposure_causes_outcome"
    M2_OUTCOME_INFLUENCES_EXPOSURE = "M2_outcome_influences_exposure"
    M3_SHARED_HERITABLE_FACTOR = "M3_shared_heritable_factor"
    M4_INDEPENDENT_HORIZONTAL_PLEIOTROPY = "M4_independent_horizontal_pleiotropy"
    M5_DISTINCT_CAUSAL_VARIANTS_IN_LD = "M5_distinct_causal_variants_in_ld"
    M6_FAMILY_LEVEL_CONFOUNDING = "M6_family_level_confounding"
    M7_SELECTION_INDUCED_ASSOCIATION = "M7_selection_induced_association"
    M8_MEASUREMENT_OR_PHENOTYPE_MISMATCH = "M8_measurement_or_phenotype_mismatch"


class ModelCompatibility(str, Enum):
    COMPATIBLE = "COMPATIBLE"
    LESS_SUPPORTED_UNDER_COMPARISON = "LESS_SUPPORTED_UNDER_COMPARISON"
    CONTRADICTED_UNDER_ASSUMPTIONS = "CONTRADICTED_UNDER_ASSUMPTIONS"
    NOT_TESTED = "NOT_TESTED"
    UNIDENTIFIABLE = "UNIDENTIFIABLE"


@dataclass(frozen=True)
class EquivalenceWitness:
    """MR-437: Constructive witness showing Gamma = theta*gamma + alpha = theta'*gamma + alpha'."""

    reference_theta: float
    alternative_theta: float
    reference_direct_effect: tuple[float, ...]
    alternative_direct_effect: tuple[float, ...]
    observational_difference: float
    distinguishing_assumption: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "reference_theta": self.reference_theta,
            "alternative_theta": self.alternative_theta,
            "reference_direct_effect": list(self.reference_direct_effect),
            "alternative_direct_effect": list(self.alternative_direct_effect),
            "observational_difference": self.observational_difference,
            "distinguishing_assumption": self.distinguishing_assumption,
        }


def construct_equivalence_witness(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    *,
    reference_theta: float,
    alternative_theta: float = 0.0,
    distinguishing_assumption: str = "exclusion_restriction_or_pleiotropy_bound",
) -> EquivalenceWitness:
    """Construct alpha' = alpha + (theta - theta') * gamma proving observational equivalence without restrictions on alpha."""
    g = np.asarray(gamma, dtype=np.float64).ravel()
    G = np.asarray(Gamma, dtype=np.float64).ravel()
    if g.shape != G.shape or g.size == 0:
        raise ValueError("gamma and Gamma must be non-empty 1D arrays of identical length.")
    alpha_ref = G - reference_theta * g
    alpha_alt = alpha_ref + (reference_theta - alternative_theta) * g
    obs_diff = float(np.max(np.abs((reference_theta * g + alpha_ref) - (alternative_theta * g + alpha_alt))))
    return EquivalenceWitness(
        reference_theta=float(reference_theta),
        alternative_theta=float(alternative_theta),
        reference_direct_effect=tuple(float(x) for x in alpha_ref),
        alternative_direct_effect=tuple(float(x) for x in alpha_alt),
        observational_difference=obs_diff,
        distinguishing_assumption=distinguishing_assumption,
    )


@dataclass(frozen=True)
class ObservationalEquivalenceReport:
    model_states: dict[str, ModelCompatibility]
    causal_direction_uniquely_established: bool
    compatible_models: tuple[str, ...]
    summary: str
    diagnostic_statuses: dict[str, str] = ()  # type: ignore[assignment]
    equivalence_witness: EquivalenceWitness | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "model_states": {k: v.value for k, v in self.model_states.items()},
            "causal_direction_uniquely_established": self.causal_direction_uniquely_established,
            "compatible_models": list(self.compatible_models),
            "summary": self.summary,
            "diagnostic_statuses": dict(self.diagnostic_statuses) if isinstance(self.diagnostic_statuses, dict) else {},
        }
        if self.equivalence_witness is not None:
            out["equivalence_witness"] = self.equivalence_witness.to_dict()
        return out


def audit_observational_equivalence(
    *,
    primary_null_rejected: bool,
    heterogeneity_detected: bool | None = None,
    heterogeneity_status: DiagnosticStatus | None = None,
    coloc_shared_supported: bool | None = None,
    coloc_distinct_supported: bool | None = None,
    reverse_mr_tested: bool = False,
    reverse_mr_supported: bool = False,
    within_family_tested: bool = False,
    within_family_concordant: bool = False,
    correlated_pleiotropy_tested: bool = False,
    selection_bias_controlled: bool = False,
    equivalence_witness: EquivalenceWitness | None = None,
) -> ObservationalEquivalenceReport:
    """Classify competing causal and noncausal explanations without fabricating posteriors (MR-303, MR-427, MR-436)."""
    if heterogeneity_status is not None:
        het_stat = heterogeneity_status
    elif heterogeneity_detected is True:
        het_stat = DiagnosticStatus.DETECTED
    elif heterogeneity_detected is False:
        het_stat = DiagnosticStatus.NOT_DETECTED
    else:
        het_stat = DiagnosticStatus.NOT_RUN

    diag_map: dict[str, str] = {
        "heterogeneity": het_stat.value,
        "reverse_mr": (DiagnosticStatus.DETECTED if reverse_mr_supported else DiagnosticStatus.NOT_DETECTED).value
        if reverse_mr_tested
        else DiagnosticStatus.NOT_RUN.value,
        "within_family": (DiagnosticStatus.NOT_DETECTED if within_family_concordant else DiagnosticStatus.DETECTED).value
        if within_family_tested
        else DiagnosticStatus.NOT_RUN.value,
        "correlated_pleiotropy": DiagnosticStatus.DETECTED.value
        if correlated_pleiotropy_tested
        else DiagnosticStatus.NOT_RUN.value,
    }

    states: dict[str, ModelCompatibility] = {}

    states[CompetingModel.M0_NO_CAUSAL_EFFECT.value] = (
        ModelCompatibility.CONTRADICTED_UNDER_ASSUMPTIONS
        if primary_null_rejected
        else ModelCompatibility.COMPATIBLE
    )
    states[CompetingModel.M1_EXPOSURE_CAUSES_OUTCOME.value] = (
        ModelCompatibility.COMPATIBLE if primary_null_rejected else ModelCompatibility.LESS_SUPPORTED_UNDER_COMPARISON
    )
    if not reverse_mr_tested:
        states[CompetingModel.M2_OUTCOME_INFLUENCES_EXPOSURE.value] = ModelCompatibility.NOT_TESTED
    else:
        states[CompetingModel.M2_OUTCOME_INFLUENCES_EXPOSURE.value] = (
            ModelCompatibility.COMPATIBLE if reverse_mr_supported else ModelCompatibility.LESS_SUPPORTED_UNDER_COMPARISON
        )

    states[CompetingModel.M3_SHARED_HERITABLE_FACTOR.value] = (
        ModelCompatibility.UNIDENTIFIABLE if not correlated_pleiotropy_tested else ModelCompatibility.COMPATIBLE
    )
    if het_stat == DiagnosticStatus.DETECTED:
        states[CompetingModel.M4_INDEPENDENT_HORIZONTAL_PLEIOTROPY.value] = ModelCompatibility.COMPATIBLE
    elif het_stat in (DiagnosticStatus.NOT_RUN, DiagnosticStatus.UNAVAILABLE):
        states[CompetingModel.M4_INDEPENDENT_HORIZONTAL_PLEIOTROPY.value] = ModelCompatibility.NOT_TESTED
    else:
        states[CompetingModel.M4_INDEPENDENT_HORIZONTAL_PLEIOTROPY.value] = ModelCompatibility.UNIDENTIFIABLE

    if coloc_distinct_supported:
        states[CompetingModel.M5_DISTINCT_CAUSAL_VARIANTS_IN_LD.value] = ModelCompatibility.COMPATIBLE
    elif coloc_shared_supported:
        states[CompetingModel.M5_DISTINCT_CAUSAL_VARIANTS_IN_LD.value] = (
            ModelCompatibility.LESS_SUPPORTED_UNDER_COMPARISON
        )
    else:
        states[CompetingModel.M5_DISTINCT_CAUSAL_VARIANTS_IN_LD.value] = ModelCompatibility.NOT_TESTED

    if not within_family_tested:
        states[CompetingModel.M6_FAMILY_LEVEL_CONFOUNDING.value] = ModelCompatibility.NOT_TESTED
    else:
        states[CompetingModel.M6_FAMILY_LEVEL_CONFOUNDING.value] = (
            ModelCompatibility.LESS_SUPPORTED_UNDER_COMPARISON
            if within_family_concordant
            else ModelCompatibility.COMPATIBLE
        )

    states[CompetingModel.M7_SELECTION_INDUCED_ASSOCIATION.value] = (
        ModelCompatibility.LESS_SUPPORTED_UNDER_COMPARISON
        if selection_bias_controlled
        else ModelCompatibility.UNIDENTIFIABLE
    )
    states[CompetingModel.M8_MEASUREMENT_OR_PHENOTYPE_MISMATCH.value] = ModelCompatibility.UNIDENTIFIABLE

    compat = tuple(k for k, v in states.items() if v == ModelCompatibility.COMPATIBLE)
    non_m1_compat = [k for k in compat if k != CompetingModel.M1_EXPOSURE_CAUSES_OUTCOME.value]
    unique = (
        primary_null_rejected
        and len(non_m1_compat) == 0
        and reverse_mr_tested
        and within_family_tested
        and correlated_pleiotropy_tested
    )
    summary = (
        "Causal direction uniquely supported within tested models."
        if unique
        else "Multiple causal or noncausal explanations remain compatible or untested; causal direction is not uniquely established."
    )
    return ObservationalEquivalenceReport(
        model_states=states,
        causal_direction_uniquely_established=unique,
        compatible_models=compat,
        summary=summary,
        diagnostic_statuses=diag_map,
        equivalence_witness=equivalence_witness,
    )
