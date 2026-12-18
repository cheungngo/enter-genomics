"""ATLAS-R2 intrinsic vs measured variance-component non-identifiability assessment (Em06-B)."""
from __future__ import annotations
from dataclasses import dataclass
from enter_magma.cellular.experimental.nonvac_scdrs.contracts import VarianceComponentStatus


@dataclass(frozen=True, slots=True)
class VarianceComponentAssessment:
    observed_variability: float
    measurement_model: str
    measurement_variability_known: bool
    covariance_zero_assumed: bool
    status: VarianceComponentStatus
    identifiability_status: str
    bar_increment: int = 0


def assess_variance_components(
    observed_variance: float,
    *,
    measurement_variance: float | None = None,
    covariance_zero_assumed: bool = False,
    measurement_model: str = "Y = X + eps",
) -> VarianceComponentAssessment:
    if observed_variance < 0.0:
        raise ValueError("observed_variance must be non-negative.")
    if measurement_variance is None or not covariance_zero_assumed:
        return VarianceComponentAssessment(
            observed_variability=observed_variance,
            measurement_model=measurement_model,
            measurement_variability_known=measurement_variance is not None,
            covariance_zero_assumed=covariance_zero_assumed,
            status=VarianceComponentStatus.VARIANCE_COMPONENTS_UNRESOLVED,
            identifiability_status="UNIDENTIFIED",
            bar_increment=0,
        )
    return VarianceComponentAssessment(
        observed_variability=observed_variance,
        measurement_model=measurement_model,
        measurement_variability_known=True,
        covariance_zero_assumed=True,
        status=VarianceComponentStatus.INTRINSIC_VARIATION_MODEL_DEPENDENT,
        identifiability_status="MODEL_DEPENDENT",
        bar_increment=0,
    )
