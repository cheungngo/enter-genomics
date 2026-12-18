"""ENTER-DISCRIMINATE abstract quantitative identification diagnostics (DISC-R1..R10).

All diagnostics are experimental, quarantined under ADR-005 (``experimental=True``,
``promotable=False``), and preserve ``BAR_INCREMENT = 0``.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from enter_genomics.contracts.evidence_integrity import AnnotationProvenance
from enter_genomics.discriminate.algos_a import (
    ReuseBudgetLedger,
    fibre_minimax_assessment,
    multiwidth_cancellation,
    multiwidth_spectral_gap,
)
from enter_genomics.evidence.graph import EvidenceGraph
from enter_genomics.evidence.integrity import assess_supply_certificate
from enter_genomics.version import BAR_INCREMENT


def assess_separate(
    signal_basis: Sequence[Sequence[float]] | np.ndarray,
    nuisance_basis: Sequence[Sequence[float]] | np.ndarray,
    *,
    tol: float = 1e-8,
) -> dict[str, Any]:
    """DISC-R1 (ENTER-SEPARATE): Principal angle separation between signal and nuisance subspaces."""
    S = np.asarray(signal_basis, dtype=float)
    N = np.asarray(nuisance_basis, dtype=float)
    if S.ndim != 2 or N.ndim != 2 or S.shape[0] != N.shape[0]:
        raise ValueError("signal_basis and nuisance_basis must be 2D matrices with matching row counts.")
    Qs, _ = np.linalg.qr(S)
    Qn, _ = np.linalg.qr(N)
    sv = np.linalg.svd(Qs.T @ Qn, compute_uv=False)
    max_cos = float(np.clip(sv[0], 0.0, 1.0)) if sv.size > 0 else 0.0
    min_angle_rad = float(np.arccos(max_cos))
    separated = bool(max_cos < 1.0 - tol)
    return {
        "program_id": "DISC-R1",
        "name": "ENTER-SEPARATE",
        "max_principal_cosine": max_cos,
        "min_principal_angle_rad": min_angle_rad,
        "subspaces_separated": separated,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_supply(provenances: Sequence[AnnotationProvenance]) -> dict[str, Any]:
    """DISC-R2 (ENTER-SUPPLY): Audit external evidence supply vs outcome-fitted annotations."""
    res = assess_supply_certificate(provenances)
    res["program_id"] = "DISC-R2"
    res["name"] = "ENTER-SUPPLY"
    return res


def assess_alias_coloc(
    ld_matrix: Sequence[Sequence[float]] | np.ndarray,
    *,
    alias_threshold: float = 0.95,
) -> dict[str, Any]:
    """DISC-R3 (ENTER-ALIAS-COLOC): Detect high-LD variant aliasing ambiguity in colocalization loci."""
    R = np.asarray(ld_matrix, dtype=float)
    if R.ndim != 2 or R.shape[0] != R.shape[1] or R.shape[0] == 0:
        raise ValueError("ld_matrix must be a non-empty square 2D matrix.")
    abs_r = np.abs(R)
    np.fill_diagonal(abs_r, 0.0)
    aliased_pairs = [
        [int(i), int(j)]
        for i in range(R.shape[0])
        for j in range(i + 1, R.shape[0])
        if abs_r[i, j] >= alias_threshold
    ]
    return {
        "program_id": "DISC-R3",
        "name": "ENTER-ALIAS-COLOC",
        "alias_threshold": float(alias_threshold),
        "aliased_pair_count": len(aliased_pairs),
        "aliased_pairs": aliased_pairs,
        "single_variant_identification_ambiguous": len(aliased_pairs) > 0,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_quotient_twas(
    weight_matrix: Sequence[Sequence[float]] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    *,
    rtol: float = 1e-10,
) -> dict[str, Any]:
    """DISC-R4 (ENTER-QUOTIENT-TWAS): Assess quotient-space estimability of TWAS gene/isoform contrasts."""
    from enter_core.observation.geometry import assess_linear_target_estimability

    est = assess_linear_target_estimability(weight_matrix, contrast, rtol=rtol)
    return {
        "program_id": "DISC-R4",
        "name": "ENTER-QUOTIENT-TWAS",
        "estimable": est["estimable"],
        "target_estimability_state": est["target_estimability_state"],
        "relative_null_projection_norm": est["relative_null_projection_norm"],
        "target_coverage_kappa": est["target_coverage_kappa"],
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_margin_mr(
    effect_estimate: float,
    standard_error: float,
    pleiotropy_bound: float,
) -> dict[str, Any]:
    """DISC-R5 (ENTER-MARGIN-MR): Compute sign-identification margin under bounded pleiotropy."""
    if standard_error <= 0.0 or pleiotropy_bound < 0.0:
        raise ValueError("standard_error must be > 0 and pleiotropy_bound must be >= 0.")
    lower = float(effect_estimate - pleiotropy_bound)
    upper = float(effect_estimate + pleiotropy_bound)
    sign_preserved = bool(lower > 0.0 or upper < 0.0)
    return {
        "program_id": "DISC-R5",
        "name": "ENTER-MARGIN-MR",
        "point_estimate": float(effect_estimate),
        "pleiotropy_bound": float(pleiotropy_bound),
        "identification_interval": [lower, upper],
        "sign_identified_under_bound": sign_preserved,
        "causal_proof_established": False,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_depend(graph: EvidenceGraph) -> dict[str, Any]:
    """DISC-R6 (ENTER-DEPEND): Audit dataset/reference dependence without treating missing edges as independence."""
    summary = graph.count_independent_primary_datasets()
    pairs = graph.assess_dependence_matrix()
    return {
        "program_id": "DISC-R6",
        "name": "ENTER-DEPEND",
        "dependence_pairs": pairs,
        "independence_summary": summary,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_stable_ld(
    ld_matrix: Sequence[Sequence[float]] | np.ndarray,
    perturbation_norm: float,
    *,
    k: int = 1,
) -> dict[str, Any]:
    """DISC-R7 (ENTER-STABLE-LD): Spectral-gap LD subspace stability check."""
    R = np.asarray(ld_matrix, dtype=float)
    if R.ndim != 2 or R.shape[0] != R.shape[1] or R.shape[0] < 2:
        raise ValueError("ld_matrix must be a square 2D matrix of dimension >= 2.")
    eigs = np.linalg.eigvalsh(0.5 * (R + R.T))
    res = multiwidth_spectral_gap(eigs, perturbation_norm, k=k)
    res["program_id"] = "DISC-R7"
    res["name"] = "ENTER-STABLE-LD"
    return res


def assess_cancel(
    t_w: float,
    t_2w: float,
    t_4w: float,
    *,
    alpha: float = 1.0,
    smooth_scaling_applicable: bool = True,
) -> dict[str, Any]:
    """DISC-R8 (ENTER-CANCEL): Three-width bias-cancellation check."""
    res = multiwidth_cancellation(t_w, t_2w, t_4w, alpha=alpha, smooth_scaling_applicable=smooth_scaling_applicable)
    res["program_id"] = "DISC-R8"
    res["name"] = "ENTER-CANCEL"
    return res


def assess_sequential(
    total_budget: float,
    allocations: Sequence[float],
    *,
    history_dependent: bool = True,
) -> dict[str, Any]:
    """DISC-R9 (ENTER-SEQUENTIAL): Sequential reuse-budget simulation."""
    ledger = ReuseBudgetLedger(total_budget=total_budget)
    steps = [
        ledger.allocate(f"step_{i + 1}", float(a), history_dependent=history_dependent)
        for i, a in enumerate(allocations)
    ]
    return {
        "program_id": "DISC-R9",
        "name": "ENTER-SEQUENTIAL",
        "total_budget": float(total_budget),
        "remaining_budget": ledger.remaining_budget,
        "terminal_reached": ledger.terminal_reached,
        "steps": steps,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_enclose(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    *,
    radius_r: float,
    noise_delta: float,
    y: Sequence[float] | np.ndarray | None = None,
) -> dict[str, Any]:
    """DISC-R10 (ENTER-ENCLOSE): Identified-set minimax enclosure bounds."""
    res = fibre_minimax_assessment(design_matrix, contrast, radius_r=radius_r, noise_delta=noise_delta, y=y)
    res["program_id"] = "DISC-R10"
    res["name"] = "ENTER-ENCLOSE"
    return res
