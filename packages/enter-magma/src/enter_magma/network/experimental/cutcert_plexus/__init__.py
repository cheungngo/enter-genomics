"""SHIELD-R2 CutCert-Plexus boundary-aware active-module and gene-ranking assessment (ADR-005 quarantined)."""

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

RESEARCH_ID = "SHIELD-R2"
EXPERIMENTAL = True
PROMOTABLE = False
from enter_magma._compat import BAR_INCREMENT

__all__ = [
    "BAR_INCREMENT",
    "EXPERIMENTAL",
    "GeneAttributionStatus",
    "NetworkBoundaryAssessment",
    "NetworkDefinition",
    "NetworkEvidenceSource",
    "PROMOTABLE",
    "RESEARCH_ID",
    "RankingNestingStatus",
    "assess_nested_selection",
    "classify_module_gene_evidence",
    "compute_boundary_assessment",
]
