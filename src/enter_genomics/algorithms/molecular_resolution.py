"""Molecular Resolution Set & Distinguishability Diagnostics (ENTER-SIS 4.0 / Sections 6 & 12)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

import numpy as np

from enter_genomics.version import BAR_INCREMENT


class MolecularResolutionState(str, Enum):
    LOCUS_RESOLVED = "LOCUS_RESOLVED"
    SHARED_SIGNAL_RESOLVED = "SHARED_SIGNAL_RESOLVED"
    VARIANT_PARTIALLY_RESOLVED = "VARIANT_PARTIALLY_RESOLVED"
    GENE_SET_RESOLVED = "GENE_SET_RESOLVED"
    GENE_AMBIGUOUS = "GENE_AMBIGUOUS"
    TISSUE_AMBIGUOUS = "TISSUE_AMBIGUOUS"
    CAUSAL_ORDER_AMBIGUOUS = "CAUSAL_ORDER_AMBIGUOUS"
    NONIDENTIFIABLE = "NONIDENTIFIABLE"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


COMPETING_LOCUS_MODELS: Mapping[str, str] = {
    "M0": "No reproducible shared signal",
    "M1": "Candidate-1 specific mediation",
    "M2": "Candidate-2 specific mediation",
    "M3": "Joint molecular mediation",
    "M4": "Shared regulatory variant affecting multiple genes",
    "M5": "Horizontal pleiotropy",
    "M6": "Distinct signals correlated through LD",
    "M7": "Unmeasured neighboring gene",
    "M8": "Cell-composition-dependent bulk eQTL",
    "M9": "Tissue-specific or ancestry-specific mechanism",
}


@dataclass(frozen=True)
class MolecularDistinguishabilityAudit:
    numerical_rank: int
    effective_rank: float
    singular_values: tuple[float, ...]
    condition_number: float
    resolution_state: MolecularResolutionState
    warning: str | None
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "numerical_rank": self.numerical_rank,
            "effective_rank": self.effective_rank,
            "singular_values": list(self.singular_values),
            "condition_number": self.condition_number,
            "resolution_state": self.resolution_state.value,
            "warning": self.warning,
            "bar_increment": self.bar_increment,
        }


def audit_molecular_distinguishability(
    B_x: np.ndarray,
    *,
    condition_threshold: float = 15.0,
) -> MolecularDistinguishabilityAudit:
    """Audit numerical rank, effective rank, and condition number kappa(B_X) = sigma_max / sigma_min."""
    mat = np.asarray(B_x, dtype=float)
    if mat.ndim != 2 or mat.shape[0] < 2 or mat.shape[1] < 2 or not np.all(np.isfinite(mat)):
        return MolecularDistinguishabilityAudit(
            numerical_rank=0,
            effective_rank=0.0,
            singular_values=(),
            condition_number=float("inf"),
            resolution_state=MolecularResolutionState.INSUFFICIENT_DATA,
            warning="Instrument-exposure matrix B_X must be finite 2D with at least 2 instruments and 2 exposures.",
        )

    s = np.linalg.svd(mat, compute_uv=False)
    s_pos = s[s > 1e-12]
    num_rank = int(s_pos.size)
    if num_rank < mat.shape[1]:
        kappa = float("inf")
    else:
        kappa = float(s[0] / s[-1])

    # Roy-Vetterli entropy effective rank
    p = s_pos / float(np.sum(s_pos)) if s_pos.size else np.array([])
    eff_rank = float(np.exp(-np.sum(p * np.log(p)))) if p.size else 0.0

    if num_rank < mat.shape[1]:
        state = MolecularResolutionState.NONIDENTIFIABLE
        warn = f"Rank-deficient exposure matrix (rank={num_rank} < {mat.shape[1]}); genes cannot be uniquely separated."
    elif kappa > condition_threshold:
        state = MolecularResolutionState.GENE_AMBIGUOUS
        warn = (
            f"Ill-conditioned exposure matrix kappa(B_X)={kappa:.2f} > {condition_threshold:.1f}; "
            "competing molecular mediators remain observationally ambiguous."
        )
    else:
        state = MolecularResolutionState.GENE_SET_RESOLVED
        warn = None

    return MolecularDistinguishabilityAudit(
        numerical_rank=num_rank,
        effective_rank=eff_rank,
        singular_values=tuple(float(v) for v in s),
        condition_number=kappa,
        resolution_state=state,
        warning=warn,
        bar_increment=BAR_INCREMENT,
    )


@dataclass(frozen=True)
class MolecularResolutionSet:
    locus: str
    candidates: tuple[str, ...]
    shared_signal_supported: bool
    unique_gene_identified: bool
    causal_variant_identified: bool
    resolution_state: MolecularResolutionState
    competing_models: tuple[str, ...]
    unresolved_obligations: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def to_resolution_certificate(self) -> dict[str, Any]:
        return {
            "entity": self.locus,
            "resolution": {
                "locus": "supported" if self.shared_signal_supported else "unsupported",
                "causal_variant": "resolved" if self.causal_variant_identified else "unresolved",
                "unique_molecular_gene": "resolved" if self.unique_gene_identified else "unresolved",
                "state": self.resolution_state.value,
                "clinical_intervention": "not_evaluated",
            },
            "compatible_candidates": list(self.candidates),
            "competing_models": [
                {"id": m, "description": COMPETING_LOCUS_MODELS.get(m, m)} for m in self.competing_models
            ],
            "open_obligations": list(self.unresolved_obligations),
            "bar_increment": self.bar_increment,
        }


def resolve_competing_coloc_candidates(
    *,
    locus: str,
    candidate_pp_h4: Mapping[str, float],
    lead_eqtl_variants: Mapping[str, str],
    B_x: np.ndarray | None = None,
    pp_threshold: float = 0.80,
) -> MolecularResolutionSet:
    """Prevent selecting a unique causal gene merely because PP.H4=0.993 vs 0.991 at a shared regulatory locus."""
    strong = tuple(g for g, pp in candidate_pp_h4.items() if pp >= pp_threshold)
    if not strong:
        return MolecularResolutionSet(
            locus=locus,
            candidates=tuple(candidate_pp_h4.keys()),
            shared_signal_supported=False,
            unique_gene_identified=False,
            causal_variant_identified=False,
            resolution_state=MolecularResolutionState.INSUFFICIENT_DATA,
            competing_models=("M0", "M6"),
            unresolved_obligations=("reproducible_shared_signal",),
        )

    shared_lead_snps = len({lead_eqtl_variants.get(g) for g in strong if lead_eqtl_variants.get(g)}) == 1
    dist_audit = audit_molecular_distinguishability(B_x) if B_x is not None else None

    if len(strong) > 1 and (shared_lead_snps or (dist_audit and dist_audit.resolution_state in (
        MolecularResolutionState.GENE_AMBIGUOUS, MolecularResolutionState.NONIDENTIFIABLE
    ))):
        return MolecularResolutionSet(
            locus=locus,
            candidates=strong,
            shared_signal_supported=True,
            unique_gene_identified=False,
            causal_variant_identified=False,
            resolution_state=MolecularResolutionState.GENE_AMBIGUOUS,
            competing_models=("M1", "M2", "M3", "M4", "M5", "M8"),
            unresolved_obligations=(
                "independent_molecular_instruments",
                "conditional_gene_separation",
                "multi_signal_colocalization",
                "independent_ancestry_matched_qtl",
                "cell_type_specific_qtl",
            ),
        )

    return MolecularResolutionSet(
        locus=locus,
        candidates=strong,
        shared_signal_supported=True,
        unique_gene_identified=(len(strong) == 1 and (dist_audit is None or dist_audit.warning is None)),
        causal_variant_identified=False,
        resolution_state=MolecularResolutionState.SHARED_SIGNAL_RESOLVED,
        competing_models=("M1", "M4", "M5", "M7"),
        unresolved_obligations=("causal_variant_fine_mapping", "exclusion_restriction"),
    )
