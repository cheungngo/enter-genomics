"""SHIELD-R3 Pullback-XPASS and ENTER-PRS prediction, transfer, and ensemble identifiability contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np

from enter_genomics.contracts.exchanges import ExchangeContractError, PredictionWeightSet
from enter_genomics.contracts.variants import VariantUniverse
from enter_genomics.version import BAR_INCREMENT


class CohortOverlapStatus(str, Enum):
    KNOWN_INDEPENDENT = "KNOWN_INDEPENDENT"
    KNOWN_OVERLAP = "KNOWN_OVERLAP"
    PARTIAL_OVERLAP = "PARTIAL_OVERLAP"
    UNKNOWN_OVERLAP = "UNKNOWN_OVERLAP"
    SAME_DATASET = "SAME_DATASET"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class TransferStatus(str, Enum):
    FEATURE_DISTRIBUTION_ASSESSED = "FEATURE_DISTRIBUTION_ASSESSED"
    FEATURE_DISTRIBUTION_SIMILAR = "FEATURE_DISTRIBUTION_SIMILAR"
    JOINT_DISTRIBUTION_UNAVAILABLE = "JOINT_DISTRIBUTION_UNAVAILABLE"
    CONDITIONAL_RELATIONSHIP_UNVERIFIED = "CONDITIONAL_RELATIONSHIP_UNVERIFIED"
    TRANSFER_ASSUMPTION_REQUIRED = "TRANSFER_ASSUMPTION_REQUIRED"
    TRANSFER_RISK_NOT_IDENTIFIED = "TRANSFER_RISK_NOT_IDENTIFIED"
    TRANSFER_EVALUATED_WITHIN_SCOPE = "TRANSFER_EVALUATED_WITHIN_SCOPE"


@dataclass(frozen=True, slots=True)
class PolygenicWeightSet:
    """Polygenic prediction weights — explicitly NOT interchangeable with TWAS PredictionWeightSet (SHIELD-INV-028)."""

    model_id: str
    trait_id: str
    universe: VariantUniverse
    weights: tuple[float, ...]
    population_scope: str
    effect_scale: str = "standardized_beta"
    bar_increment: int = BAR_INCREMENT


@dataclass(frozen=True, slots=True)
class DirectedTransferContract:
    source_study_id: str
    target_study_id: str
    source_population_definition: str
    target_population_definition: str
    phenotype_comparability: str
    measurement_comparability: str
    feature_overlap_fraction: float
    tuning_evaluation_overlap: CohortOverlapStatus
    conditional_outcome_verified: bool = False
    status: TransferStatus = TransferStatus.CONDITIONAL_RELATIONSHIP_UNVERIFIED
    bar_increment: int = BAR_INCREMENT

    @property
    def transfer_direction(self) -> str:
        return f"{self.source_study_id} -> {self.target_study_id}"

    @property
    def independent_evaluation_allowed(self) -> bool:
        return self.tuning_evaluation_overlap == CohortOverlapStatus.KNOWN_INDEPENDENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/DirectedTransferContractV1",
            "research_id": "SHIELD-R3",
            "source_study_id": self.source_study_id,
            "target_study_id": self.target_study_id,
            "transfer_direction": self.transfer_direction,
            "source_population_definition": self.source_population_definition,
            "target_population_definition": self.target_population_definition,
            "phenotype_comparability": self.phenotype_comparability,
            "measurement_comparability": self.measurement_comparability,
            "feature_overlap_fraction": self.feature_overlap_fraction,
            "tuning_evaluation_overlap": self.tuning_evaluation_overlap.value,
            "independent_evaluation_allowed": self.independent_evaluation_allowed,
            "conditional_outcome_verified": self.conditional_outcome_verified,
            "status": self.status.value,
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class StackingGeometryAssessment:
    component_names: tuple[str, ...]
    condition_number: float | None
    min_eigenvalue: float
    prediction_function_status: str
    component_attribution_status: str
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/StackingGeometryEvidenceV1",
            "component_names": list(self.component_names),
            "condition_number": self.condition_number,
            "min_eigenvalue": self.min_eigenvalue,
            "prediction_function_status": self.prediction_function_status,
            "component_attribution_status": self.component_attribution_status,
            "bar_increment": self.bar_increment,
        }


def validate_prs_not_twas_weight(obj: Any) -> PredictionWeightSet:
    """SHIELD-INV-028: Reject PolygenicWeightSet supplied as a TWAS PredictionWeightSet."""
    if isinstance(obj, PolygenicWeightSet):
        raise ExchangeContractError(
            "PolygenicWeightSet cannot be substituted for TWAS PredictionWeightSet (SHIELD-INV-028)."
        )
    if not isinstance(obj, PredictionWeightSet):
        raise ExchangeContractError(f"Expected TWAS PredictionWeightSet, got {type(obj).__name__}.")
    return obj


def assess_stacking_geometry(
    corr_matrix: np.ndarray,
    component_names: tuple[str, ...],
    *,
    collinearity_tol: float = 1e-8,
    high_cond_threshold: float = 30.0,
) -> StackingGeometryAssessment:
    """Separate combined prediction stability from component weight identifiability (SHIELD-INV-026)."""
    arr = np.asarray(corr_matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] != len(component_names):
        raise ValueError("Correlation matrix shape must match component_names length.")
    sym = 0.5 * (arr + arr.T)
    eigs = np.linalg.eigvalsh(sym)
    min_eig = float(eigs[0])
    max_eig = float(eigs[-1])
    if min_eig <= collinearity_tol:
        return StackingGeometryAssessment(
            component_names=component_names,
            condition_number=None,
            min_eigenvalue=min_eig,
            prediction_function_status="COMBINED_PREDICTION_STABLE",
            component_attribution_status="COMPONENT_ATTRIBUTION_UNIDENTIFIED",
        )
    cond = float(max_eig / min_eig)
    attr_status = (
        "COMPONENT_WEIGHTS_ILL_CONDITIONED"
        if cond >= high_cond_threshold
        else "COMPONENT_WEIGHTS_CONDITIONED_WITHIN_MODEL"
    )
    return StackingGeometryAssessment(
        component_names=component_names,
        condition_number=cond,
        min_eigenvalue=min_eig,
        prediction_function_status="COMBINED_PREDICTION_STABLE",
        component_attribution_status=attr_status,
    )


def bounded_loss_tv_bound(*, loss_upper_bound: float | None, joint_tv_distance: float) -> float:
    """Compute |R_P(f) - R_Q(f)| <= M * d_TV(P, Q) ONLY when loss is declared bounded (SH-B039)."""
    if loss_upper_bound is None or loss_upper_bound <= 0.0 or not np.isfinite(loss_upper_bound):
        raise ValueError("Bounded-loss transfer certificate requires a finite positive loss_upper_bound M.")
    if not (0.0 <= joint_tv_distance <= 1.0):
        raise ValueError("joint_tv_distance must lie in [0, 1].")
    return float(loss_upper_bound * joint_tv_distance)
