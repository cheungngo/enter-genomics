"""Gene Universe Certificates, Separated Cell-Scoring Identities & True Locus Leave-Out (Section 8.3-8.5)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence


class CellScoringMethod(str, Enum):
    SCDRS_REFERENCE = "SCDRS_REFERENCE"
    ENTER_CELL_SCDRS_COMPATIBLE = "ENTER_CELL_SCDRS_COMPATIBLE"
    ENTER_PB_MATCHED_SCORE = "ENTER_PB_MATCHED_SCORE"
    CURATED_PROGRAM_ENRICHMENT = "CURATED_PROGRAM_ENRICHMENT"


@dataclass(frozen=True)
class GeneUniverseCertificate:
    panel_name: str
    scoring_method: CellScoringMethod
    n_gwas_genes: int
    n_assayed_genes: int
    n_matched_genes: int
    n_retained_genes: int
    weighted_coverage: float
    background_universe_size: int
    coverage_adequate: bool
    min_weighted_coverage: float
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "panel_name": self.panel_name,
            "scoring_method": self.scoring_method.value,
            "n_gwas_genes": self.n_gwas_genes,
            "n_assayed_genes": self.n_assayed_genes,
            "n_matched_genes": self.n_matched_genes,
            "n_retained_genes": self.n_retained_genes,
            "weighted_coverage": self.weighted_coverage,
            "background_universe_size": self.background_universe_size,
            "coverage_adequate": self.coverage_adequate,
            "min_weighted_coverage": self.min_weighted_coverage,
            "bar_increment": self.bar_increment,
        }


def compute_gene_universe_certificate(
    *,
    panel_name: str,
    scoring_method: CellScoringMethod,
    target_gene_weights: Mapping[str, float],
    assayed_genes: Sequence[str],
    retained_genes: Sequence[str] | None = None,
    min_weighted_coverage: float = 0.50,
) -> GeneUniverseCertificate:
    """Compute unweighted and weighted coverage C_w = sum_{matched}|w_g| / sum_{target}|w_g|."""
    assayed_set = set(assayed_genes)
    retained_set = set(retained_genes) if retained_genes is not None else assayed_set
    matched = [g for g in target_gene_weights if g in assayed_set]
    retained = [g for g in matched if g in retained_set]

    total_abs_w = sum(abs(float(w)) for w in target_gene_weights.values())
    matched_abs_w = sum(abs(float(target_gene_weights[g])) for g in retained)
    c_w = float(matched_abs_w / total_abs_w) if total_abs_w > 0.0 else 0.0

    return GeneUniverseCertificate(
        panel_name=panel_name,
        scoring_method=scoring_method,
        n_gwas_genes=len(target_gene_weights),
        n_assayed_genes=len(assayed_set),
        n_matched_genes=len(matched),
        n_retained_genes=len(retained),
        weighted_coverage=c_w,
        background_universe_size=len(assayed_set),
        coverage_adequate=(c_w >= min_weighted_coverage),
        min_weighted_coverage=min_weighted_coverage,
        bar_increment=0,
    )


def leave_one_locus_out_genes(
    gene_coords: Mapping[str, tuple[str, int, int]],
    *,
    chrom: str,
    window_start: int,
    window_end: int,
) -> tuple[list[str], list[str]]:
    """Remove an entire genomic/LD locus window (e.g. APOE+TOMM40+NECTIN2 together), not a single gene."""
    excluded: list[str] = []
    retained: list[str] = []
    target_chr = str(chrom).upper()
    for gene, (g_chr, g_start, g_end) in sorted(gene_coords.items()):
        if str(g_chr).upper() == target_chr and not (g_end < window_start or g_start > window_end):
            excluded.append(gene)
        else:
            retained.append(gene)
    return retained, excluded
