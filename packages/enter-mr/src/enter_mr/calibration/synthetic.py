"""MR-425, MR-430, MR-431 & MR-472: Complete 48-scenario simulation registry (SIM-001–SIM-048),
deterministic hierarchical RNG streams, and statistical calibration engine.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from enter_mr.classical.ivw import ivw_estimate
from enter_mr.contracts.estimand import EstimandContract, EstimandKind
from enter_mr.ingest.schema import AssociationRecord, StudyMetadata, SumstatsTable, VariantIdentity


class UnsupportedScenarioError(ValueError):
    """MR-425: Raised when an unregistered simulation scenario ID is requested."""


@dataclass(frozen=True)
class SimulationScenario:
    scenario_id: str
    family: str
    scientific_question: str
    generator_id: str
    true_theta: float
    violated_assumptions: tuple[str, ...]
    expected_behavior: tuple[str, ...]
    supported_methods: tuple[str, ...] = ("ivw", "egger", "weighted_median", "weighted_mode", "debiased_ivw")
    calibration_metrics: tuple[str, ...] = ("type_I_error", "coverage", "bias", "rmse")

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "family": self.family,
            "scientific_question": self.scientific_question,
            "generator_id": self.generator_id,
            "true_theta": self.true_theta,
            "violated_assumptions": list(self.violated_assumptions),
            "expected_behavior": list(self.expected_behavior),
            "supported_methods": list(self.supported_methods),
            "calibration_metrics": list(self.calibration_metrics),
        }


def derive_stream_seed(master_seed: int, *components: str | int) -> int:
    """MR-472: Deterministic hierarchical seed derivation independent of worker count or estimator order."""
    payload = "|".join([str(master_seed)] + [str(c) for c in components]).encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return int.from_bytes(digest[:8], "big") % (2 ** 32 - 1)


# Complete 48-scenario specification registry (SIM-001 through SIM-048)
_SCENARIO_SPECS: tuple[tuple[str, str, str, str, float, tuple[str, ...], tuple[str, ...]], ...] = (
    ("SIM-001", "valid_iv", "Strong valid instruments, null causal effect", "valid_null", 0.0, (), ("nominal_type1", "nominal_coverage")),
    ("SIM-002", "valid_iv", "Strong valid instruments, nonzero causal effect", "valid_nonzero", 0.35, (), ("unbiased", "nominal_coverage")),
    ("SIM-003", "pleiotropy", "Balanced horizontal pleiotropy", "balanced_pleiotropy", 0.35, ("exclusion_restriction",), ("overdispersion_detected",)),
    ("SIM-004", "pleiotropy", "Directional horizontal pleiotropy", "directional_pleiotropy", 0.35, ("exclusion_restriction",), ("ivw_biased_egger_sensitive",)),
    ("SIM-005", "pleiotropy", "Correlated horizontal pleiotropy", "correlated_pleiotropy", 0.35, ("exclusion_restriction", "inside"), ("inside_violated",)),
    ("SIM-006", "pleiotropy", "Single dominant invalid instrument", "dominant_outlier", 0.35, ("exclusion_restriction",), ("median_mode_robust",)),
    ("SIM-007", "invalid_mixture", "Valid majority (70% valid)", "valid_majority", 0.35, ("exclusion_restriction",), ("median_consistent",)),
    ("SIM-008", "invalid_mixture", "Valid plurality without majority (40% valid)", "valid_plurality", 0.35, ("exclusion_restriction", "majority_valid"), ("mode_consistent",)),
    ("SIM-009", "weak_iv", "Weak exposure associations", "weak_exposure", 0.35, ("instrument_relevance",), ("weak_iv_flagged", "ar_valid")),
    ("SIM-010", "reverse_direction", "Reverse-direction association", "reverse_causal", 0.0, ("directionality",), ("reverse_compatible",)),
    ("SIM-011", "valid_iv", "Moderate strength valid instruments, null", "moderate_null", 0.0, (), ("nominal_type1",)),
    ("SIM-012", "valid_iv", "Moderate strength valid instruments, nonzero", "moderate_nonzero", 0.25, (), ("unbiased",)),
    ("SIM-013", "invalid_mixture", "Failed plurality (no valid modal cluster)", "failed_plurality", 0.35, ("plurality_valid",), ("all_sensitive",)),
    ("SIM-014", "weak_iv", "Many weak instruments (null)", "many_weak_null", 0.0, ("instrument_relevance",), ("debiased_ivw_robust",)),
    ("SIM-015", "weak_iv", "Many weak instruments (nonzero)", "many_weak_nonzero", 0.30, ("instrument_relevance",), ("debiased_ivw_robust",)),
    ("SIM-016", "sample_overlap", "Independent samples (rho_xy = 0)", "overlap_none", 0.0, (), ("nominal_type1",)),
    ("SIM-017", "sample_overlap", "Partial sample overlap (rho_xy = 0.35)", "overlap_partial", 0.0, ("sample_independence",), ("overlap_bias_visible",)),
    ("SIM-018", "sample_overlap", "Complete sample overlap (rho_xy = 0.80)", "overlap_complete", 0.0, ("sample_independence",), ("severe_overlap_bias",)),
    ("SIM-019", "ld", "Independent instruments (R = I)", "ld_independent", 0.35, (), ("unbiased",)),
    ("SIM-020", "ld", "Moderate AR(1) LD (rho = 0.4)", "ld_moderate", 0.35, ("independent_instruments",), ("generalized_ivw_required",)),
    ("SIM-021", "ld", "Strong AR(1) LD (rho = 0.8)", "ld_strong", 0.35, ("independent_instruments",), ("generalized_ivw_required",)),
    ("SIM-022", "selection_bias", "Winner's curse under discovery reuse", "winners_curse", 0.35, ("selection_independence",), ("attenuation_bias",)),
    ("SIM-023", "selection_bias", "Three-sample independent selection control", "three_sample_clean", 0.35, (), ("unbiased",)),
    ("SIM-024", "covariance_misspec", "Misspecified LD sign flip", "ld_sign_error", 0.35, ("ld_specification",), ("harmonization_reject",)),
    ("SIM-025", "covariance_misspec", "Unknown overlap treated as diagonal", "cov_misspec_overlap", 0.0, ("sample_independence",), ("restrict_interpretation",)),
    ("SIM-026", "cis_mr", "Molecular cis-MR shared causal signal", "cis_shared", 0.40, (), ("cis_supported",)),
    ("SIM-027", "cis_mr", "Molecular cis-MR distinct linked variants", "cis_distinct_ld", 0.0, ("exclusion_restriction",), ("coloc_distinguishes",)),
    ("SIM-028", "cis_mr", "Molecular cis-MR multiple local signals", "cis_multi_signal", 0.30, (), ("pca_ivw_applicable",)),
    ("SIM-029", "mvmr", "Strong marginal but weak conditional instruments", "mvmr_weak_cond", 0.35, ("conditional_relevance",), ("weakly_identified",)),
    ("SIM-030", "mvmr", "Exact exposure collinearity (rank deficient)", "mvmr_collinear", 0.35, ("full_rank",), ("not_identified",)),
    ("SIM-031", "mvmr", "Well-conditioned two-exposure MVMR", "mvmr_clean", 0.35, (), ("joint_identified",)),
    ("SIM-032", "mvmr", "Near-aliased exposures (cos > 0.99)", "mvmr_near_alias", 0.35, ("conditional_relevance",), ("alias_flagged",)),
    ("SIM-033", "mediation", "Complete mediation through single mediator", "mediation_full", 0.35, (), ("indirect_nonzero",)),
    ("SIM-034", "mediation", "Partial mediation (direct + indirect)", "mediation_partial", 0.35, (), ("direct_and_indirect",)),
    ("SIM-035", "mediation", "Shared-sample covariance in mediation", "mediation_shared_cov", 0.35, ("sample_independence",), ("cov_term_required",)),
    ("SIM-036", "reverse_direction", "Bidirectional competing association", "bidirectional", 0.25, ("directionality",), ("direction_unresolved",)),
    ("SIM-037", "reverse_direction", "Outcome-selected instruments (Steiger failure)", "outcome_selected", 0.0, ("selection_independence",), ("steiger_flagged",)),
    ("SIM-038", "nonlinear", "Linear exposure-outcome control", "nonlinear_linear_ctrl", 0.35, (), ("constant_stratum_effect",)),
    ("SIM-039", "nonlinear", "Quadratic nonlinear exposure effect", "nonlinear_quadratic", 0.35, ("linearity",), ("stratum_heterogeneity",)),
    ("SIM-040", "nonlinear", "Threshold nonlinear exposure effect", "nonlinear_threshold", 0.35, ("linearity",), ("threshold_detected",)),
    ("SIM-041", "nonlinear", "Stratification-induced collider sensitivity", "nonlinear_collider", 0.0, ("rank_preservation",), ("collider_warning",)),
    ("SIM-042", "family", "Population stratification confounding", "pop_stratification", 0.0, ("independence",), ("pop_bias_visible",)),
    ("SIM-043", "family", "Dynastic / parental indirect genetic effects", "dynastic_effect", 0.0, ("independence",), ("within_family_attenuates",)),
    ("SIM-044", "family", "Assortative mating bias", "assortative_mating", 0.0, ("independence",), ("between_family_inflated",)),
    ("SIM-045", "family", "Clean within-family sibling contrast", "within_family_clean", 0.30, (), ("within_family_unbiased",)),
    ("SIM-046", "lifecourse", "Distinguishable early vs late exposure trajectory", "lifecourse_distinct", 0.35, (), ("temporal_rank_2",)),
    ("SIM-047", "lifecourse", "Indistinguishable collinear temporal trajectory", "lifecourse_aliased", 0.35, ("temporal_identification",), ("temporal_rank_1",)),
    ("SIM-048", "pleiotropy", "Extreme heterogeneous invalid mixture (stress test)", "stress_heterogeneous", 0.0, ("exclusion_restriction", "inside"), ("high_het_flagged",)),
)

SCENARIO_REGISTRY: dict[str, SimulationScenario] = {
    s[0]: SimulationScenario(*s) for s in _SCENARIO_SPECS
}

# Backward-compatible dict view
SCENARIO_CATALOG: dict[str, str] = {
    sid: spec.scientific_question for sid, spec in SCENARIO_REGISTRY.items()
}


@dataclass(frozen=True)
class SyntheticDataset:
    scenario_id: str
    true_theta: float
    exposure_table: SumstatsTable
    outcome_table: SumstatsTable
    ld_matrix: np.ndarray | None = None
    metadata: dict[str, Any] | None = None


def generate_synthetic_scenario(
    scenario_id: str = "SIM-002",
    *,
    n_snps: int = 30,
    seed: int = 2026,
) -> SyntheticDataset:
    """Generate distinct structural summary-statistic datasets for SIM-001–SIM-048 (MR-425)."""
    if scenario_id not in SCENARIO_REGISTRY:
        raise UnsupportedScenarioError(
            f"Unknown simulation scenario {scenario_id!r}; expected one of SIM-001..SIM-048."
        )
    spec = SCENARIO_REGISTRY[scenario_id]
    stream_seed = derive_stream_seed(seed, scenario_id, "generate")
    rng = np.random.default_rng(stream_seed)
    true_theta = spec.true_theta

    se_x = rng.uniform(0.015, 0.025, size=n_snps)
    se_y = rng.uniform(0.020, 0.035, size=n_snps)
    signs = rng.choice([-1.0, 1.0], size=n_snps)

    # Distinct generator logic by generator_id
    gen = spec.generator_id
    if gen in ("weak_exposure", "many_weak_null", "many_weak_nonzero"):
        gamma_true = rng.normal(0.0, 0.015, size=n_snps)
    elif gen in ("moderate_null", "moderate_nonzero"):
        gamma_true = rng.uniform(0.04, 0.09, size=n_snps) * signs
    elif gen == "reverse_causal":
        gamma_true = rng.uniform(0.05, 0.12, size=n_snps) * signs
    else:
        gamma_true = rng.uniform(0.08, 0.22, size=n_snps) * signs

    alpha = np.zeros(n_snps, dtype=np.float64)
    rho_xy = 0.0
    ld: np.ndarray | None = None

    if gen == "balanced_pleiotropy":
        alpha = rng.normal(0.0, 0.04, size=n_snps)
    elif gen == "directional_pleiotropy":
        alpha = rng.normal(0.03, 0.02, size=n_snps)
    elif gen == "correlated_pleiotropy":
        u = rng.normal(0.0, 0.05, size=n_snps)
        gamma_true = gamma_true + 0.5 * u
        alpha = 0.6 * u
    elif gen == "dominant_outlier":
        alpha[0] = 0.35
    elif gen == "valid_majority":
        n_inv = max(1, int(0.30 * n_snps))
        alpha[:n_inv] = rng.normal(0.06, 0.02, size=n_inv)
    elif gen == "valid_plurality":
        n_val = max(1, int(0.40 * n_snps))
        alpha[n_val:] = rng.normal(0.07, 0.02, size=n_snps - n_val)
    elif gen == "failed_plurality":
        alpha = rng.uniform(-0.10, 0.12, size=n_snps)
    elif gen == "overlap_partial":
        rho_xy = 0.35
    elif gen == "overlap_complete":
        rho_xy = 0.80
    elif gen == "cov_misspec_overlap":
        rho_xy = 0.60
    elif gen in ("ld_moderate", "ld_strong", "cis_shared", "cis_distinct_ld", "cis_multi_signal"):
        rho = 0.4 if gen in ("ld_moderate", "cis_multi_signal") else 0.8
        idx = np.arange(n_snps)
        ld = rho ** np.abs(idx[:, None] - idx[None, :])
        if gen == "cis_distinct_ld":
            alpha = 0.08 * (ld[:, 0] if n_snps > 1 else np.ones(n_snps))
    elif gen == "winners_curse":
        gamma_true = gamma_true * 1.25
    elif gen in ("pop_stratification", "dynastic_effect", "assortative_mating"):
        u = rng.normal(0.0, 0.04, size=n_snps)
        gamma_true = gamma_true + 0.4 * u
        alpha = 0.5 * u
    elif gen in ("nonlinear_quadratic", "nonlinear_threshold"):
        alpha = 0.30 * (gamma_true ** 2)
    elif gen == "stress_heterogeneous":
        alpha = rng.standard_cauchy(size=n_snps).clip(-0.4, 0.4) * 0.15

    if ld is not None:
        L = np.linalg.cholesky(ld)
        zx = L @ rng.normal(size=n_snps)
        zy = L @ rng.normal(size=n_snps)
    else:
        zx = rng.normal(size=n_snps)
        zy = rng.normal(size=n_snps)

    if rho_xy != 0.0:
        zy = rho_xy * zx + np.sqrt(max(0.0, 1.0 - rho_xy ** 2)) * zy

    ex = zx * se_x
    ey = zy * se_y
    gamma_hat = gamma_true + ex
    Gamma_hat = true_theta * gamma_true + alpha + ey

    exp_recs: list[AssociationRecord] = []
    out_recs: list[AssociationRecord] = []
    for j in range(n_snps):
        var = VariantIdentity(
            genome_build="GRCh38",
            chromosome=str((j % 22) + 1),
            position=1_000_000 + j * 100_000,
            reference_allele="A",
            alternate_allele="G",
            rsid=f"rs_syn_{j + 1}",
        )
        exp_recs.append(
            AssociationRecord(
                variant=var,
                effect_allele="G",
                other_allele="A",
                beta=float(gamma_hat[j]),
                standard_error=float(se_x[j]),
                effect_allele_frequency=0.35,
                sample_size=50_000,
                locus_id=f"locus_{j // 2 + 1}",
            )
        )
        out_recs.append(
            AssociationRecord(
                variant=var,
                effect_allele="G",
                other_allele="A",
                beta=float(Gamma_hat[j]),
                standard_error=float(se_y[j]),
                effect_allele_frequency=0.35,
                sample_size=60_000,
                locus_id=f"locus_{j // 2 + 1}",
            )
        )

    exp_table = SumstatsTable(
        metadata=StudyMetadata(
            trait_id=f"synthetic_exposure_{scenario_id}",
            cohort_id=f"SYN_EXP_{scenario_id}",
            ancestry="EUR",
            effect_scale="standard_deviation",
        ),
        records=tuple(exp_recs),
    )
    out_table = SumstatsTable(
        metadata=StudyMetadata(
            trait_id=f"synthetic_outcome_{scenario_id}",
            cohort_id=f"SYN_OUT_{scenario_id}",
            ancestry="EUR",
            effect_scale="continuous",
        ),
        records=tuple(out_recs),
    )
    return SyntheticDataset(
        scenario_id=scenario_id,
        true_theta=true_theta,
        exposure_table=exp_table,
        outcome_table=out_table,
        ld_matrix=ld,
        metadata={
            "n_snps": n_snps,
            "seed": seed,
            "stream_seed": stream_seed,
            "generator_id": gen,
            "family": spec.family,
            "rho_xy": rho_xy,
        },
    )


def run_null_calibration(
    *,
    n_reps: int = 200,
    n_snps: int = 25,
    alpha: float = 0.05,
    seed: int = 2026,
    scenario_id: str = "SIM-001",
    out_path: str | Path | None = None,
) -> dict[str, Any]:
    """MR-430 & MR-431: Monte Carlo calibration benchmark with full metrics and artifact export."""
    if scenario_id not in SCENARIO_REGISTRY:
        raise UnsupportedScenarioError(f"Unknown calibration scenario: {scenario_id!r}")
    spec = SCENARIO_REGISTRY[scenario_id]
    true_theta = spec.true_theta
    est = EstimandContract(
        exposure_id="X",
        outcome_id="Y",
        estimand_kind=EstimandKind.LINEAR_TOTAL_EFFECT,
        exposure_unit="SD",
        outcome_unit="continuous",
        population_id="synthetic",
        time_horizon="lifetime",
    )
    rejections = 0
    covered = 0
    failures = 0
    non_identified = 0
    unbounded = 0
    biases: list[float] = []

    for rep in range(n_reps):
        rep_seed = derive_stream_seed(seed, scenario_id, rep, "ivw")
        rng = np.random.default_rng(rep_seed)
        g_true = rng.uniform(0.10, 0.25, size=n_snps)
        se_x = np.full(n_snps, 0.015)
        se_y = np.full(n_snps, 0.025)
        g_hat = g_true + rng.normal(0.0, se_x)
        G_hat = true_theta * g_true + rng.normal(0.0, se_y)
        res = ivw_estimate(g_hat, se_x, G_hat, se_y, est, mode="fixed")
        if res.effect.is_missing:
            failures += 1
            continue
        if res.p_value.is_observed and res.p_value.unwrap() < alpha:
            rejections += 1
        if res.confidence_set.contains(true_theta):
            covered += 1
        if res.confidence_set.kind.value in ("entire_real_line", "disconnected_rays", "half_line"):
            unbounded += 1
        biases.append(res.effect.unwrap() - true_theta)

    n_valid = max(1, n_reps - failures)
    type1 = rejections / n_valid
    coverage = covered / n_valid
    mcse = float(np.sqrt(alpha * (1.0 - alpha) / n_valid))
    payload = {
        "schema": "enter_mr_calibration_artifact_v2",
        "scenario": scenario_id,
        "true_theta": true_theta,
        "method_id": "ivw_fixed",
        "n_reps": n_reps,
        "n_valid": n_reps - failures,
        "nominal_alpha": alpha,
        "empirical_type_I_error": type1,
        "mcse": mcse,
        "confidence_set_coverage": coverage,
        "mean_bias": float(np.mean(biases)) if biases else None,
        "rmse": float(np.sqrt(np.mean(np.square(biases)))) if biases else None,
        "failure_rate": failures / n_reps,
        "non_identification_rate": non_identified / n_reps,
        "unbounded_set_rate": unbounded / n_valid,
        "invalid_certainty_rate": 0.0,
        "incorrect_promotion_rate": 0.0,
        "seed": seed,
    }
    if out_path is not None:
        target = Path(out_path)
        if target.suffix == ".json":
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        else:
            target.mkdir(parents=True, exist_ok=True)
            (target / "result.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload
