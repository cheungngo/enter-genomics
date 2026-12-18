"""ENTER-Epigenomics (internal experimental extension): disease/tissue scope, EWAS inflation, and BED overlap (PLAN-028..029 / Section 11)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np
from scipy import stats

from enter_genomics.contracts.guards import ScientificInvariantError


class IntegrationScope(str, Enum):
    SAME_DISEASE_SAME_TISSUE = "SAME_DISEASE_SAME_TISSUE"
    SAME_DISEASE_CROSS_TISSUE = "SAME_DISEASE_CROSS_TISSUE"
    CROSS_DISEASE_SAME_TISSUE = "CROSS_DISEASE_SAME_TISSUE"
    CROSS_DISEASE_CROSS_TISSUE = "CROSS_DISEASE_CROSS_TISSUE"
    CROSS_MODAL_UNPAIRED = "CROSS_MODAL_UNPAIRED"
    PAIRED_MULTIOMIC = "PAIRED_MULTIOMIC"


@dataclass(frozen=True)
class BiologicalScope:
    """Mandatory biological context preventing cross-disease extrapolation (e.g. psoriasis -> AD, 103E-F-002)."""

    disease: str
    tissue: str
    cell_type: str
    modality: str
    developmental_stage: str = "unspecified"
    intervention: str | None = None

    def __post_init__(self) -> None:
        if not self.disease.strip() or not self.tissue.strip() or not self.modality.strip():
            raise ScientificInvariantError("EPI-001", "BiologicalScope requires non-empty disease, tissue, and modality.")


def classify_biological_integration(left: BiologicalScope, right: BiologicalScope, *, paired_donors: bool = False) -> dict[str, Any]:
    """Classify cross-dataset integration scope and cap claim ceiling on cross-disease pairings."""
    same_disease = left.disease.strip().lower() == right.disease.strip().lower()
    same_tissue = left.tissue.strip().lower() == right.tissue.strip().lower()
    if paired_donors and same_disease and same_tissue:
        scope = IntegrationScope.PAIRED_MULTIOMIC
        direct_eligible = True
    elif same_disease and same_tissue:
        scope = IntegrationScope.SAME_DISEASE_SAME_TISSUE
        direct_eligible = True
    elif same_disease:
        scope = IntegrationScope.SAME_DISEASE_CROSS_TISSUE
        direct_eligible = False
    elif same_tissue:
        scope = IntegrationScope.CROSS_DISEASE_SAME_TISSUE
        direct_eligible = False
    else:
        scope = IntegrationScope.CROSS_DISEASE_CROSS_TISSUE
        direct_eligible = False
    return {
        "integration_scope": scope.value,
        "direct_same_disease_regulation_eligible": direct_eligible,
        "claim_ceiling": (
            "SAME_DISEASE_MULTIOMIC_ASSOCIATION" if direct_eligible else "EXPLORATORY_CROSS_SCOPE_ASSOCIATION"
        ),
    }


def ewas_inflation_audit(
    *,
    target_p_values: Sequence[float],
    background_p_values: Sequence[float],
    target_fdr_frac: float,
    background_fdr_frac: float,
    pc1_phenotype_r: float | None = None,
    lambda_warn_threshold: float = 1.5,
) -> dict[str, Any]:
    """Compute genomic inflation lambda_GC and target-vs-background specificity audit (103E-F-001)."""
    tp = np.clip(np.asarray(target_p_values, dtype=float), 1e-300, 1.0)
    bp = np.clip(np.asarray(background_p_values, dtype=float), 1e-300, 1.0)
    lam_target = float(np.median(stats.chi2.isf(tp, df=1)) / stats.chi2.ppf(0.5, df=1))
    lam_bg = float(np.median(stats.chi2.isf(bp, df=1)) / stats.chi2.ppf(0.5, df=1))
    severe_inflation = lam_bg >= lambda_warn_threshold or lam_target >= lambda_warn_threshold
    parity_ratio = target_fdr_frac / max(background_fdr_frac, 1e-9)
    target_specific = (not severe_inflation) and (parity_ratio >= 2.0) and (target_fdr_frac > 0.0)

    if severe_inflation or not target_specific:
        status = "OBSERVED_GLOBAL_STRUCTURE_TARGET_SPECIFICITY_UNRESOLVED"
    else:
        status = "TARGET_ENRICHED_CALIBRATED"
    return {
        "lambda_gc_target": lam_target,
        "lambda_gc_background": lam_bg,
        "target_fdr_frac": float(target_fdr_frac),
        "background_fdr_frac": float(background_fdr_frac),
        "pc1_phenotype_r": pc1_phenotype_r,
        "severe_global_structure_flagged": severe_inflation,
        "target_specificity_resolved": target_specific,
        "status": status,
    }


def cpg_overlaps_bed_half_open(
    cpg_pos_1based: int,
    bed_intervals_0based: Sequence[tuple[int, int]],
) -> bool:
    """Verified 1-based CpG coordinate overlap against 0-based half-open [start, end) BED intervals (Section 11.3)."""
    if cpg_pos_1based < 1:
        raise ScientificInvariantError("EPI-010", f"1-based CpG coordinate must be >= 1; got {cpg_pos_1based}.")
    cpg_0based = cpg_pos_1based - 1
    for start, end in bed_intervals_0based:
        if start < 0 or end < start:
            raise ScientificInvariantError("EPI-011", f"Invalid BED interval [{start}, {end}).")
        if start <= cpg_0based < end:
            return True
    return False
