"""ENTER-MAGMA network representation and attribution contracts (SHIELD-R7)."""

from enter_genomics.contracts.shield.network import (
    GeneAttributionStatus,
    NetworkBoundaryAssessment,
    NetworkDefinition,
    NetworkEvidenceSource,
    RankingNestingStatus,
    assess_nested_selection,
    classify_module_gene_evidence,
    compute_boundary_assessment,
)

__all__ = [
    "GeneAttributionStatus",
    "NetworkBoundaryAssessment",
    "NetworkDefinition",
    "NetworkEvidenceSource",
    "RankingNestingStatus",
    "assess_nested_selection",
    "classify_module_gene_evidence",
    "compute_boundary_assessment",
]
