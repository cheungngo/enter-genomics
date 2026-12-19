"""Cross-ancestry deterministic variant ordering, signed LD alignment, and correlated composite Stouffer (Section 4.5)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.version import BAR_INCREMENT


@dataclass(frozen=True)
class CanonicalOrderedVariant:
    rsid: str
    chrom: int
    pos: int
    effect_allele: str
    other_allele: str


def deterministic_shared_variants(
    eur_variants: Sequence[CanonicalOrderedVariant],
    eas_variants: Sequence[CanonicalOrderedVariant],
    *,
    max_variants: int | None = None,
) -> tuple[list[CanonicalOrderedVariant], str]:
    """Deterministically intersect and canonically sort variants by (chrom, pos, rsid, a1, a2) with digest."""
    eas_ids = {v.rsid for v in eas_variants}
    shared = [v for v in eur_variants if v.rsid in eas_ids]
    shared.sort(key=lambda v: (v.chrom, v.pos, v.rsid, v.effect_allele, v.other_allele))
    if max_variants is not None:
        shared = shared[:max_variants]
    digest = hashlib.sha256(
        json.dumps([(v.chrom, v.pos, v.rsid, v.effect_allele, v.other_allele) for v in shared]).encode("utf-8")
    ).hexdigest()
    return shared, digest


def align_signed_ld_matrix(R: np.ndarray, orientation_signs: Sequence[int]) -> np.ndarray:
    """Enforce R_aligned = D R D where D = diag(s_1, ..., s_m), s_j in {-1, +1}."""
    R_arr = np.asarray(R, dtype=float)
    s = np.asarray(orientation_signs, dtype=float)
    if R_arr.ndim != 2 or R_arr.shape[0] != R_arr.shape[1]:
        raise ScientificInvariantError("CROSS_ANCESTRY_INVARIANT_VIOLATION", "LD matrix R must be 2D square.")
    if s.shape != (R_arr.shape[0],):
        raise ScientificInvariantError("CROSS_ANCESTRY_INVARIANT_VIOLATION", "orientation_signs length must match LD matrix dimension.")
    if not np.all(np.isin(s, [-1.0, 1.0])):
        raise ScientificInvariantError("CROSS_ANCESTRY_INVARIANT_VIOLATION", "All orientation signs must be strictly in {-1, +1}.")
    D = np.diag(s)
    return D @ R_arr @ D


def correlated_composite_stouffer(
    z_scores: Sequence[float],
    weights: Sequence[float],
    sigma_z: np.ndarray,
) -> Lifted[float]:
    """Compute overlap-aware Z_composite = (w^T Z) / sqrt(w^T Sigma_Z w) instead of assuming independence."""
    z = np.asarray(z_scores, dtype=float)
    w = np.asarray(weights, dtype=float)
    S = np.asarray(sigma_z, dtype=float)
    if z.ndim != 1 or w.shape != z.shape or S.shape != (z.size, z.size):
        return Lifted.missing(MissingReason.INPUT_MISSING, detail="Incompatible z, weights, or Sigma_Z shapes.")
    if not (np.all(np.isfinite(z)) and np.all(np.isfinite(w)) and np.all(np.isfinite(S))):
        return Lifted.missing(MissingReason.INPUT_MISSING, detail="Non-finite entries in composite Stouffer inputs.")
    denom_sq = float(w @ S @ w)
    if denom_sq <= 1e-12:
        return Lifted.missing(MissingReason.INVALID_COVARIANCE, detail=f"Non-positive composite variance w^T Sigma_Z w = {denom_sq}.")
    return Lifted.observed(float((w @ z) / np.sqrt(denom_sq)))


def shared_single_signal_marginal_abf(
    log_bf_eur: Sequence[float],
    log_bf_eas: Sequence[float],
) -> dict[str, Any]:
    """Explicitly named SHARED_SINGLE_SIGNAL_MARGINAL_ABF (never mislabeled as full MESuSiE)."""
    eur = np.asarray(log_bf_eur, dtype=float)
    eas = np.asarray(log_bf_eas, dtype=float)
    if eur.shape != eas.shape or eur.size == 0:
        raise ScientificInvariantError("CROSS_ANCESTRY_INVARIANT_VIOLATION", "log_bf_eur and log_bf_eas must be non-empty arrays of identical shape.")
    joint = eur + eas
    m = float(np.max(joint))
    w = np.exp(joint - m)
    pips = w / float(np.sum(w))
    return {
        "executed_method": "SHARED_SINGLE_SIGNAL_MARGINAL_ABF",
        "reference_method": "MESuSiE",
        "reference_parity": "NOT_EVALUATED",
        "claim_ceiling": "EXPLORATORY_ONLY",
        "joint_log_bf": joint.tolist(),
        "posterior_probs": pips.tolist(),
        "bar_increment": BAR_INCREMENT,
    }
