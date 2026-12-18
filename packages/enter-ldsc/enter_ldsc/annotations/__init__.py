"""Continuous and binary annotation contracts for ENTER-LDSC."""
from enter_ldsc.annotations.continuous import ContinuousAnnotationDefinition
from enter_ldsc.annotations.representations import AnnotationRepresentationFamily
from enter_ldsc.annotations.support import AnnotationSupportMassReport, compute_support_and_mass
from enter_ldsc.annotations.transformations import (
    RAISED_COSINE_LIPSCHITZ_BOUND,
    hard_threshold,
    raised_cosine_window,
)

__all__ = [
    "AnnotationRepresentationFamily",
    "AnnotationSupportMassReport",
    "ContinuousAnnotationDefinition",
    "RAISED_COSINE_LIPSCHITZ_BOUND",
    "compute_support_and_mass",
    "hard_threshold",
    "raised_cosine_window",
]
