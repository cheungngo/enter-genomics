"""Design-audited meta-regression and heterogeneity identification contracts (RESOLVE-R3 / Margin-MEGA)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

from enter_core.observation.contracts import TransferAssumption
from enter_core.observation.geometry import assess_design_geometry, assess_linear_target_estimability


class DesignAssessmentStatus(str, Enum):
    FULL_COLUMN_RANK = "full_column_rank"
    RANK_DEFICIENT = "rank_deficient"
    TARGET_ESTIMABLE = "target_estimable"
    TARGET_NOT_ESTIMABLE = "target_not_estimable"
    NEAR_COLLINEAR = "near_collinear"
    INSUFFICIENT_DESIGN_SUPPORT = "insufficient_design_support"
    OVERLAPPING_EXPLANATIONS = "overlapping_explanations"
    ASSUMPTION_DEPENDENT = "assumption_dependent"
    NOT_ASSESSED = "not_assessed"


@dataclass(frozen=True)
class MetaDesignAssessment:
    assessment_id: str
    numerical_status: DesignAssessmentStatus
    statistical_status: DesignAssessmentStatus
    scientific_status: DesignAssessmentStatus
    target_contrast: tuple[float, ...]
    estimable: bool
    is_mendelian_randomization: bool = False
    individual_level_gxe_established: bool = False
    causal_attribution_established: bool = False
    transfer_assumptions: tuple[TransferAssumption, ...] = ()
    limitations: tuple[str, ...] = ()
    experimental: bool = True
    promotable: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if self.is_mendelian_randomization:
            raise ValueError("Meta-regression (MR-MEGA) is not Mendelian randomization (RES-INV-014).")
        if self.individual_level_gxe_established:
            raise ValueError("Study-level meta-regression cannot establish individual-level GxE interaction (RES-INV-015).")
        if self.causal_attribution_established:
            raise ValueError("Numerical design rank or estimability does not establish causal attribution (RES-INV-013).")
        if self.promotable or self.bar_increment != 0:
            raise ValueError("Margin-MEGA remains experimental, non-promotable, with BAR_INCREMENT=0.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "research_program_id": "RESOLVE-R3",
            "assessment_id": self.assessment_id,
            "numerical_status": self.numerical_status.value,
            "statistical_status": self.statistical_status.value,
            "scientific_status": self.scientific_status.value,
            "target_contrast": list(self.target_contrast),
            "estimable": self.estimable,
            "is_mendelian_randomization": self.is_mendelian_randomization,
            "individual_level_gxe_established": self.individual_level_gxe_established,
            "causal_attribution_established": self.causal_attribution_established,
            "transfer_assumptions": [t.to_dict() for t in self.transfer_assumptions],
            "limitations": list(self.limitations),
            "experimental": self.experimental,
            "promotable": self.promotable,
            "bar_increment": self.bar_increment,
        }


def assess_meta_regression_design(
    assessment_id: str,
    design_matrix: Sequence[Sequence[float]],
    target_contrast: Sequence[float],
    *,
    transfer_assumptions: Sequence[TransferAssumption] = (),
) -> MetaDesignAssessment:
    """Evaluate three independent levels: numerical rank, linear contrast estimability, and scientific attribution."""
    geom = assess_design_geometry(design_matrix)
    est = assess_linear_target_estimability(design_matrix, target_contrast)

    if not geom.rank.full_column_rank:
        num_status = DesignAssessmentStatus.RANK_DEFICIENT
    elif geom.conditioning.near_collinear:
        num_status = DesignAssessmentStatus.NEAR_COLLINEAR
    else:
        num_status = DesignAssessmentStatus.FULL_COLUMN_RANK

    stat_status = (
        DesignAssessmentStatus.TARGET_ESTIMABLE
        if est["estimable"]
        else DesignAssessmentStatus.TARGET_NOT_ESTIMABLE
    )
    sci_status = (
        DesignAssessmentStatus.OVERLAPPING_EXPLANATIONS
        if not geom.rank.full_column_rank or geom.conditioning.near_collinear
        else DesignAssessmentStatus.ASSUMPTION_DEPENDENT
    )

    return MetaDesignAssessment(
        assessment_id=assessment_id,
        numerical_status=num_status,
        statistical_status=stat_status,
        scientific_status=sci_status,
        target_contrast=tuple(float(x) for x in target_contrast),
        estimable=bool(est["estimable"]),
        transfer_assumptions=tuple(transfer_assumptions),
        limitations=(
            "Study-level meta-regression does not test individual-level GxE interaction (RES-INV-015).",
            "Numerical estimability does not establish causal identification (RES-INV-013).",
        ),
    )
