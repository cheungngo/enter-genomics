"""SHIELD-R3 Pullback-XPASS experimental research contracts (ADR-005 quarantined)."""

from enter_genomics.contracts.shield.prediction import (
    CohortOverlapStatus,
    DirectedTransferContract,
    PolygenicWeightSet,
    StackingGeometryAssessment,
    TransferStatus,
    assess_stacking_geometry,
    bounded_loss_tv_bound,
    validate_prs_not_twas_weight,
)

RESEARCH_ID = "SHIELD-R3"
EXPERIMENTAL = True
PROMOTABLE = False
from enter_prs.version import BAR_INCREMENT

__all__ = [
    "BAR_INCREMENT",
    "CohortOverlapStatus",
    "DirectedTransferContract",
    "EXPERIMENTAL",
    "PROMOTABLE",
    "PolygenicWeightSet",
    "RESEARCH_ID",
    "StackingGeometryAssessment",
    "TransferStatus",
    "assess_stacking_geometry",
    "bounded_loss_tv_bound",
    "validate_prs_not_twas_weight",
]
