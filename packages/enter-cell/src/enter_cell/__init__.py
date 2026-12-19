"""ENTER-CELL: Donor-aware single-cell and pseudobulk genomics engine (ENTER-SIS 4.0)."""

from __future__ import annotations

from enter_cell.inference import (
    ClusterVarianceKind,
    ClusteredOLSResult,
    PairedDonorContrastResult,
    donor_clustered_ols,
    paired_donor_contrast,
)
from enter_cell.scoring import (
    CellScoringMethod,
    GeneUniverseCertificate,
    compute_gene_universe_certificate,
    leave_one_locus_out_genes,
)

__version__ = "0.1.0"
BAR_INCREMENT: int = 0

__all__ = [
    "BAR_INCREMENT",
    "CellScoringMethod",
    "ClusterVarianceKind",
    "ClusteredOLSResult",
    "GeneUniverseCertificate",
    "PairedDonorContrastResult",
    "__version__",
    "compute_gene_universe_certificate",
    "donor_clustered_ols",
    "leave_one_locus_out_genes",
    "paired_donor_contrast",
]
