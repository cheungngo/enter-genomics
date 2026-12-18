"""ATLAS-R2 NonVac-scDRS (experimental, ADR-005 quarantined, BAR_INCREMENT=0)."""
from enter_magma.cellular.experimental.nonvac_scdrs.availability import assess_incomplete_weighted_target
from enter_magma.cellular.experimental.nonvac_scdrs.contracts import TraitContrastStatus, VarianceComponentStatus
from enter_magma.cellular.experimental.nonvac_scdrs.identity import IDENTITY
from enter_magma.cellular.experimental.nonvac_scdrs.trait_contrasts import TraitContrastAssessment, assess_trait_contrast
from enter_magma.cellular.experimental.nonvac_scdrs.variance import VarianceComponentAssessment, assess_variance_components

__all__ = [
    "IDENTITY",
    "TraitContrastAssessment",
    "TraitContrastStatus",
    "VarianceComponentAssessment",
    "VarianceComponentStatus",
    "assess_incomplete_weighted_target",
    "assess_trait_contrast",
    "assess_variance_components",
]
