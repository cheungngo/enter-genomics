"""ENTER-EVIDENCE quantitative diagnostics for witness, consensus, supply, synergy, redundancy, persistence, influence, loss, and boundary separation (EV-R1..R12).

All routines are experimental, non-promotable under ADR-005, preserve BAR_INCREMENT = 0,
and use explicit runtime validation active under ``python -O``.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from enter_genomics.contracts.evidence_integrity import (
    AnnotationProvenance,
    AnnotationProvenanceKind,
    CompetingExplanationSet,
    CounterexampleWitness,
    ImplicationRelation,
    TargetRecoveryAssessment,
)
from enter_genomics.version import BAR_INCREMENT


def assess_implication_witness(
    *,
    witness_id: str,
    premise: str,
    conclusion: str,
    witness_construction: str,
    relation: ImplicationRelation = ImplicationRelation.DOES_NOT_IMPLY,
) -> CounterexampleWitness:
    """Build a verified implication witness keeping DOES_NOT_IMPLY distinct from IMPLIES_NOT (EV-R1 / EG-702)."""
    return CounterexampleWitness(
        witness_id=witness_id,
        premise=premise,
        conclusion=conclusion,
        relation=relation,
        witness_construction=witness_construction,
        proves_negation=(relation is ImplicationRelation.IMPLIES_NOT),
        experimental=True,
        bar_increment=BAR_INCREMENT,
    )


def assess_target_coverage_and_recovery(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    *,
    target_id: str = "linear_target",
    rtol: float = 1e-10,
) -> TargetRecoveryAssessment:
    """Assess target coverage kappa_c and separate target recovery from full reconstruction (EV-R2/EV-R3 / EG-711/EG-716)."""
    from enter_core.observation.geometry import assess_linear_target_estimability

    res = assess_linear_target_estimability(design_matrix, contrast, rtol=rtol)
    full_rec = bool(res["full_column_rank"])
    target_rec = bool(res["estimable"])
    kappa = res["target_coverage_kappa"]
    rho = res["relative_null_projection_norm"]
    if target_rec and not full_rec:
        note = "Target functional is recoverable despite rank-deficient design (target recovery != full reconstruction)."
    elif target_rec and full_rec:
        note = "Both full parameter vector and target functional are linearly recoverable within the declared model."
    else:
        note = "Target functional has nonzero null-space projection and is not point-identified by the design alone."
    return TargetRecoveryAssessment(
        target_id=target_id,
        target_recoverable=target_rec,
        full_parameter_recoverable=full_rec,
        target_coverage_kappa=kappa,
        relative_null_projection_rho=rho,
        note=note,
    )


def assess_consensus_explanations(
    entity_id: str,
    candidate_explanations: Sequence[str],
    eliminated_explanations: Sequence[str] = (),
) -> CompetingExplanationSet:
    """Preserve all compatible explanations at L4 without forcing a single winner (EV-R4 / EG-713)."""
    elim = set(eliminated_explanations)
    compat = tuple(sorted(set(c for c in candidate_explanations if c not in elim)))
    if len(compat) == 0:
        status = "NO_COMPATIBLE_EXPLANATION"
    elif len(compat) == 1:
        status = "SINGLE_COMPATIBLE_EXPLANATION_WITHIN_SCOPE"
    else:
        status = "MULTIPLE_COMPATIBLE_EXPLANATIONS"
    return CompetingExplanationSet(
        entity_id=entity_id,
        compatible_explanations=compat,
        eliminated_explanations=tuple(sorted(elim)),
        forced_single_winner=False,
        consensus_status=status,
    )


def assess_supply_certificate(
    provenances: Sequence[AnnotationProvenance],
) -> dict[str, Any]:
    """Audit whether supplied annotations/priors are genuinely external vs fitted on outcome data (EV-R5 / EG-707)."""
    external = [p.artifact_id for p in provenances if p.provenance_kind is AnnotationProvenanceKind.EXTERNALLY_SUPPLIED and p.independent_of_outcome]
    fitted = [p.artifact_id for p in provenances if p.provenance_kind in {AnnotationProvenanceKind.FITTED_ON_SAME_DATA, AnnotationProvenanceKind.PARTIALLY_FITTED}]
    unknown = [p.artifact_id for p in provenances if p.provenance_kind is AnnotationProvenanceKind.UNKNOWN_PROVENANCE]
    return {
        "supply_certified_external": len(provenances) > 0 and len(fitted) == 0 and len(unknown) == 0 and len(external) == len(provenances),
        "external_artifacts": external,
        "fitted_or_leaked_artifacts": fitted,
        "unknown_provenance_artifacts": unknown,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_synergy_and_redundancy(
    source_digests: Sequence[str],
    source_effects: Sequence[float],
) -> dict[str, Any]:
    """Separate genuinely distinct information sources from redundant copies (EV-R6 ENTER-SYNERGY / EV-R7 ENTER-REDUNDANCY)."""
    if len(source_digests) != len(source_effects) or not source_digests:
        raise ValueError("source_digests and source_effects must be non-empty sequences of equal length.")
    effects = np.asarray(source_effects, dtype=float)
    if not np.all(np.isfinite(effects)):
        raise ValueError("source_effects must contain finite values; preserve missingness explicitly.")

    unique_digests = sorted(set(source_digests))
    n_total = len(source_digests)
    n_unique = len(unique_digests)
    redundancy_ratio = float((n_total - n_unique) / n_total)
    # Deduplicated mean vs raw mean
    dedup_vals = []
    for d in unique_digests:
        vals = [effects[i] for i, dig in enumerate(source_digests) if dig == d]
        dedup_vals.append(float(np.mean(vals)))
    sign_agreement = bool(all(v > 0 for v in dedup_vals) or all(v < 0 for v in dedup_vals)) if n_unique >= 2 else False
    return {
        "total_records": n_total,
        "unique_source_digests": n_unique,
        "redundancy_ratio": redundancy_ratio,
        "redundancy_detected": n_unique < n_total,
        "deduplicated_mean_effect": float(np.mean(dedup_vals)),
        "multi_source_sign_concordance": sign_agreement,
        "synergy_requires_independent_verification": True,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_persistence_and_influence(
    values: Sequence[float],
    labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Leave-one-out influence and sign-persistence diagnostic (EV-R8 ENTER-PERSIST / EV-R9 ENTER-INFLUENCE)."""
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 1 or arr.size < 2:
        raise ValueError("values must be a 1D sequence with at least 2 finite entries.")
    if not np.all(np.isfinite(arr)):
        raise ValueError("values must contain only finite entries.")
    names = list(labels) if labels is not None else [f"item_{i}" for i in range(arr.size)]
    if len(names) != arr.size:
        raise ValueError("labels length must match values length.")

    full_mean = float(np.mean(arr))
    full_sign = int(np.sign(full_mean))
    loo_means = []
    influences = []
    sign_flips: list[str] = []
    for i in range(arr.size):
        mask = np.ones(arr.size, dtype=bool)
        mask[i] = False
        m_i = float(np.mean(arr[mask]))
        loo_means.append(m_i)
        influences.append(abs(full_mean - m_i))
        if int(np.sign(m_i)) != full_sign:
            sign_flips.append(names[i])

    max_idx = int(np.argmax(influences))
    return {
        "full_mean": full_mean,
        "max_leave_one_out_shift": float(influences[max_idx]),
        "most_influential_item": names[max_idx],
        "sign_persistent_under_loo": len(sign_flips) == 0,
        "sign_flipping_items": sign_flips,
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }


def assess_boundary_vs_structural_uniqueness(
    design_matrix: Sequence[Sequence[float]] | np.ndarray,
    y: Sequence[float] | np.ndarray,
    contrast: Sequence[float] | np.ndarray,
    radius_r: float,
    *,
    rtol: float = 1e-10,
) -> dict[str, Any]:
    """Distinguish STRUCTURAL_ESTIMABILITY from CONSTRAINT_INDUCED_UNIQUENESS (EV-R11 ENTER-BOUNDARY / DISC-R11).

    On nonempty ``F_0(y) = {beta : A beta = y, ||beta||_2 <= R}``, ``c^T beta`` is constant
    iff ``c_perp = 0`` (structural estimability) OR ``||A^+ y||_2 = R`` (constraint-induced
    boundary singleton).
    """
    A = np.asarray(design_matrix, dtype=float)
    yv = np.asarray(y, dtype=float)
    cv = np.asarray(contrast, dtype=float)
    if A.ndim != 2 or yv.ndim != 1 or cv.ndim != 1 or A.shape[0] != yv.shape[0] or A.shape[1] != cv.shape[0]:
        raise ValueError("Incompatible shapes for design_matrix, y, and contrast.")
    if radius_r < 0.0 or not np.isfinite(radius_r):
        raise ValueError("radius_r must be finite and non-negative.")

    beta_min_norm, *_ = np.linalg.lstsq(A, yv, rcond=rtol)
    resid = float(np.linalg.norm(A @ beta_min_norm - yv))
    beta_norm = float(np.linalg.norm(beta_min_norm))

    if resid > max(1e-8, rtol * max(1.0, float(np.linalg.norm(yv)))) or beta_norm > radius_r + 1e-9:
        return {
            "fibre_nonempty": False,
            "uniqueness_mechanism": "EMPTY_FIBRE",
            "min_norm_solution_norm": beta_norm,
            "radius_r": float(radius_r),
            "half_width": None,
            "experimental": True,
            "promotable": False,
            "bar_increment": BAR_INCREMENT,
        }

    from enter_core.observation.geometry import assess_linear_target_estimability

    est = assess_linear_target_estimability(A, cv, rtol=rtol)
    rho_c = float(est["relative_null_projection_norm"])
    c_perp_norm = rho_c * float(np.linalg.norm(cv))
    slack_sq = max(0.0, float(radius_r) ** 2 - beta_norm ** 2)
    half_width = float(c_perp_norm * np.sqrt(slack_sq))
    at_boundary = abs(beta_norm - float(radius_r)) <= max(1e-9, rtol * max(1.0, float(radius_r)))

    if est["estimable"]:
        mechanism = "STRUCTURAL_ESTIMABILITY"
    elif at_boundary:
        mechanism = "CONSTRAINT_INDUCED_UNIQUENESS"
    else:
        mechanism = "PARTIALLY_IDENTIFIED_INTERVAL"

    center = float(np.dot(cv, beta_min_norm))
    return {
        "fibre_nonempty": True,
        "uniqueness_mechanism": mechanism,
        "center_value": center,
        "half_width": half_width,
        "interval": [center - half_width, center + half_width],
        "min_norm_solution_norm": beta_norm,
        "radius_r": float(radius_r),
        "relative_null_projection_rho": rho_c,
        "target_coverage_kappa": est["target_coverage_kappa"],
        "experimental": True,
        "promotable": False,
        "bar_increment": BAR_INCREMENT,
    }
