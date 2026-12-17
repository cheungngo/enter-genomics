"""Experimental statistical meta-analysis namespace (RESOLVE-R3 / Margin-MEGA)."""

from enter_genomics.experimental.meta_analysis.contracts import (
    DesignAssessmentStatus,
    MetaDesignAssessment,
    assess_meta_regression_design,
)
from enter_genomics.experimental.meta_analysis.identity import (
    BAR_INCREMENT,
    IS_MENDELIAN_RANDOMIZATION,
    PROMOTABLE,
    RESEARCH_PROGRAM_ID,
)

__all__ = [
    "BAR_INCREMENT",
    "DesignAssessmentStatus",
    "IS_MENDELIAN_RANDOMIZATION",
    "MetaDesignAssessment",
    "PROMOTABLE",
    "RESEARCH_PROGRAM_ID",
    "assess_meta_regression_design",
]
