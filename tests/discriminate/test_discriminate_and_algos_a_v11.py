"""Tests for ENTER-DISCRIMINATE (DISC-R1..R14), Enter-Genomics-Algos-A v1.1 corrections, and P0 math fixes."""

from __future__ import annotations

import numpy as np
import pytest

from enter_core.observation.geometry import TargetEstimabilityState, assess_linear_target_estimability
from enter_fmap.diagnostics.numerical import assess_matrix_representation
from enter_fmap.resolution.contracts import RefinementClassification, ResolutionClass
from enter_fmap.resolution.refinement import compare_identified_sets
from enter_genomics.discriminate import (
    AllocationDependenceMode,
    ReuseBudgetLedger,
    assess_alias_coloc,
    assess_cancel,
    assess_chrono_dag,
    assess_enclose,
    assess_margin_mr,
    assess_quotient_twas,
    assess_separate,
    assess_sequential,
    assess_stable_ld,
    fibre_minimax_assessment,
    multiwidth_cancellation,
    multiwidth_convex_hull_dual,
    multiwidth_spectral_gap,
)


def test_scale_invariant_estimability_zero_target_and_coverage_identity() -> None:
    A = np.array([[1.0, 1.0]])
    c1 = np.array([1.0, 0.0])
    c_tiny = 1e-12 * c1
    c_huge = 1e12 * c1

    r1 = assess_linear_target_estimability(A, c1)
    rt = assess_linear_target_estimability(A, c_tiny)
    rh = assess_linear_target_estimability(A, c_huge)

    assert r1["estimable"] is False
    assert rt["estimable"] is False
    assert rh["estimable"] is False
    assert np.isclose(r1["relative_null_projection_norm"], rt["relative_null_projection_norm"], atol=1e-12)
    assert np.isclose(r1["relative_null_projection_norm"], rh["relative_null_projection_norm"], atol=1e-12)
    # kappa_c + rho_c^2 == 1
    assert np.isclose(r1["target_coverage_kappa"] + r1["relative_null_projection_norm"] ** 2, 1.0, atol=1e-12)

    rz = assess_linear_target_estimability(A, [0.0, 0.0])
    assert rz["target_estimability_state"] == TargetEstimabilityState.ZERO_TARGET.value

    # Singular value sitting inside the tolerance ambiguity band -> NUMERICAL_RANK_UNRESOLVED
    A_ambig = np.diag([1.0, 1e-10])
    ra = assess_linear_target_estimability(A_ambig, [0.0, 1.0], rtol=1e-10)
    assert ra["target_estimability_state"] == TargetEstimabilityState.NUMERICAL_RANK_UNRESOLVED.value
    assert ra["estimable"] is False


def test_enter_fmap_inertia_vs_full_rank_and_refinement_witness_fail_closed() -> None:
    indef = np.diag([2.0, -1.0, 0.0])
    res = assess_matrix_representation(indef, artifact_id="indef-test")
    assert res.inertia == (1, 1, 1)
    assert res.rank == 2  # full numerical rank n_+ + n_-
    assert res.positive_rank == 1

    # Without an explicit witness, strict subset must NOT fabricate WIT-STRICT-SUBSET
    unverified = compare_identified_sets(
        target_id="g1",
        coarse_observation_id="coarse",
        fine_observation_id="fine",
        coarse_identified_set=["a", "b"],
        fine_identified_set=["a"],
    )
    assert unverified.resolution_class is ResolutionClass.UNRESOLVED_REFINEMENT
    assert unverified.refinement_witness is not None
    assert unverified.refinement_witness.refinement_classification is RefinementClassification.UNVERIFIED_REFINEMENT


def test_disc_r11_fibre_minimax_boundary_singleton_and_exact_equality() -> None:
    # Boundary singleton counterexample: A = (1, 0), y = 1, R = 1, c = (0, 1)^T => beta_2 = 0 despite c_perp != 0
    A = np.array([[1.0, 0.0]])
    c = np.array([0.0, 1.0])
    res_boundary = fibre_minimax_assessment(A, c, radius_r=1.0, noise_delta=0.2, y=[1.0])
    assert res_boundary["bounded_fibre_classification"]["uniqueness_mechanism"] == "CONSTRAINT_INDUCED_UNIQUENESS"
    assert np.isclose(res_boundary["bounded_fibre_classification"]["half_width"], 0.0, atol=1e-12)
    assert res_boundary["exact_equality_holds"] is True
    assert res_boundary["global_convexity_in_tau_claimed"] is False

    # Interior fibre with c_perp != 0 is partially identified
    res_interior = fibre_minimax_assessment(A, c, radius_r=2.0, noise_delta=0.2, y=[1.0])
    assert res_interior["bounded_fibre_classification"]["uniqueness_mechanism"] == "PARTIALLY_IDENTIFIED_INTERVAL"
    assert np.isclose(res_interior["bounded_fibre_classification"]["half_width"], np.sqrt(3.0), atol=1e-10)

    # Exact minimax check for full-rank A = diag(2, 1), c = (1, 0): M = min(R*1, delta/2)
    A2 = np.diag([2.0, 1.0])
    c2 = np.array([1.0, 0.0])
    res_exact = fibre_minimax_assessment(A2, c2, radius_r=1.0, noise_delta=0.5)
    assert np.isclose(res_exact["minimax_bound_M"], 0.25, atol=1e-6)
    assert np.isclose(res_exact["row_space_noise_scale"], 0.25, atol=1e-12)


def test_disc_r12_reuse_budget_conditional_gaussian_and_terminal_allocation() -> None:
    ledger = ReuseBudgetLedger(total_budget=1.0)
    s1 = ledger.allocate("step1", 0.4, history_dependent=True)
    assert s1["distribution_guarantee"] == AllocationDependenceMode.CONDITIONALLY_GAUSSIAN.value
    assert s1["unconditional_independence_claimed"] is False
    assert s1["allocation_state"] == "INTERIOR_ALLOCATION"

    # Terminal allocation C_rem == alpha_k must not divide by zero
    s2 = ledger.allocate("step2", 0.6, history_dependent=True)
    assert s2["allocation_state"] == "TERMINAL_ALLOCATION"
    assert s2["residual_status"] == "NO_RESIDUAL_STATISTIC"
    assert s2["residual_variance_scale"] is None
    assert ledger.terminal_reached is True

    with pytest.raises(ValueError):
        ledger.allocate("step3", 0.1)


def test_disc_r13_chronodag_4d_equicorrelation_counterexample() -> None:
    # 4D equicorrelation -0.4: every 3x3 minor has min eig 1 - 0.8 = +0.2 (triplewise PSD),
    # but 4x4 matrix has min eig 1 - 1.2 = -0.2 (NOT globally PSD)!
    R4 = np.full((4, 4), -0.4)
    np.fill_diagonal(R4, 1.0)
    res = assess_chrono_dag(R4)
    assert res["triplewise_psd"] is True
    assert res["global_psd"] is False
    assert res["triplewise_psd_without_global_psd"] is True
    assert res["p2_slope_universal_bound_imported"] is False

    # Zero correlation pair reports linear-correlation-only semantics
    R_zero = np.eye(3)
    res_z = assess_chrono_dag(R_zero)
    assert len(res_z["zero_correlation_pairs"]) == 3
    assert all(p["general_independence_established"] is False for p in res_z["zero_correlation_pairs"])


def test_disc_r14_multiwidth_a_b_c_and_disc_r1_to_r10() -> None:
    # MultiWidth-A: T(w) = c0 + c1 * w^2 => alpha=2 exact cancellation Delta_3^(2) == 0
    mw_a = multiwidth_cancellation(t_w=1.0 + 3.0 * (1.0 ** 2), t_2w=1.0 + 3.0 * (2.0 ** 2), t_4w=1.0 + 3.0 * (4.0 ** 2), alpha=2.0)
    assert np.isclose(mw_a["delta_3"], 0.0, atol=1e-12)

    # MultiWidth-B: failing gap condition -> GAP_CONDITION_NOT_SATISFIED, proven_unstable=False
    mw_b = multiwidth_spectral_gap([3.0, 2.5, 1.0], perturbation_norm=0.4, k=1)
    assert mw_b["status"] == "GAP_CONDITION_NOT_SATISFIED"
    assert mw_b["stability_assessment"] == "STABILITY_UNRESOLVED"
    assert mw_b["proven_unstable"] is False

    # MultiWidth-C: interior point x* in conv(P) -> HULL_MEMBERSHIP_WITNESSED without 0/0
    pts = np.array([[0.0, 0.0], [2.0, 0.0], [0.0, 2.0]])
    mw_c_in = multiwidth_convex_hull_dual(pts, [0.5, 0.5])
    assert mw_c_in["status"] == "HULL_MEMBERSHIP_WITNESSED"
    assert mw_c_in["distance_to_hull"] == 0.0
    assert mw_c_in["hull_membership_implies_pareto_optimality"] is False

    mw_c_out = multiwidth_convex_hull_dual(pts, [2.0, 2.0])
    assert mw_c_out["status"] == "STRICTLY_SEPARATED_FROM_HULL"
    assert mw_c_out["distance_to_hull"] > 0.5

    # DISC-R1..R10 smoke checks
    assert assess_separate([[1.0], [0.0]], [[0.0], [1.0]])["subspaces_separated"] is True
    assert assess_alias_coloc([[1.0, 0.99], [0.99, 1.0]])["single_variant_identification_ambiguous"] is True
    assert assess_quotient_twas([[1.0, 1.0]], [1.0, 1.0])["estimable"] is True
    assert assess_margin_mr(0.5, 0.1, 0.2)["sign_identified_under_bound"] is True
    assert assess_stable_ld([[2.0, 0.0], [0.0, 0.5]], 0.1)["gap_condition_satisfied"] is True
    assert np.isclose(assess_cancel(4.0, 13.0, 49.0, alpha=2.0)["delta_3"], 0.0, atol=1e-12)
    assert assess_sequential(1.0, [0.3, 0.7])["terminal_reached"] is True
    assert assess_enclose([[1.0, 0.0]], [1.0, 0.0], radius_r=1.0, noise_delta=0.5)["exact_equality_holds"] is True
