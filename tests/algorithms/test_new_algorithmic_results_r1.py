"""Verification suite for all 14 New Algorithmic Results (Revision 1: EG-ALG-09B through EG-ALG-21).

Every worked numerical example from *ENTER-Genomics — New Algorithmic Results, Revision 1.md*
is verified alongside monotonicity, invariance, ADR-005 quarantine, and BAR_INCREMENT = 0.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from enter_genomics.algorithms import (
    ALGORITHM_CATALOG,
    budget_retained_explanations,
    certified_independence_capacity,
    claim_ceiling_meet,
    compute_robustness_radius,
    dependence_robust_exclusion_bound,
    exact_dependence_lp_bound,
    exact_target_resolution_interval,
    extract_minimal_convex_conflict,
    interval_incompatibility_radius,
    joint_law_ambiguity_certificate,
    metric_aware_target_coverage,
    noise_aware_target_resolution,
    one_observation_refinement_gain,
    reference_sign_breakdown_radius,
    subset_refinement_gain,
    unified_resolution_certificate,
)


def test_algorithm_catalog_has_all_14_quarantined_entries() -> None:
    assert len(ALGORITHM_CATALOG) == 14
    assert all(a["status"] == "EXPERIMENTAL_ADR_005" for a in ALGORITHM_CATALOG)


def test_eg_alg_09b_rconsensus_worked_example_and_invariants() -> None:
    exps = {
        "H1": [],
        "H2": [["A"], ["A"], ["A"]],
        "H3": [["A", "B"], ["B", "C"], ["A", "C"]],
        "H4": [["A"], ["B"], ["C"]],
    }
    assert compute_robustness_radius("H1", exps["H1"]).robustness_radius == 0.0
    assert compute_robustness_radius("H2", exps["H2"]).robustness_radius == 1.0
    assert compute_robustness_radius("H3", exps["H3"]).robustness_radius == 2.0
    assert compute_robustness_radius("H4", exps["H4"]).robustness_radius == 3.0

    b0 = budget_retained_explanations(exps, 0)["retained_explanations"]
    b1 = budget_retained_explanations(exps, 1)["retained_explanations"]
    b2 = budget_retained_explanations(exps, 2)["retained_explanations"]
    b3 = budget_retained_explanations(exps, 3)["retained_explanations"]
    assert b0 == ["H1"]
    assert b1 == ["H1", "H2"]
    assert b2 == ["H1", "H2", "H3"]
    assert b3 == ["H1", "H2", "H3", "H4"]
    # Budget monotonicity
    assert set(b0) <= set(b1) <= set(b2) <= set(b3)
    # Duplicate invariance
    dup = compute_robustness_radius("H2_dup", [["A"]] * 10)
    assert dup.robustness_radius == 1.0
    assert dup.experimental is True and dup.bar_increment == 0


def test_eg_alg_10b_repcap_worked_example_and_refinement_monotonicity() -> None:
    pairs = {
        ("A", "B"): "VERIFIED_INDEPENDENT",
        ("A", "C"): "UNKNOWN",
        ("A", "D"): "DEPENDENT",
        ("B", "C"): "VERIFIED_INDEPENDENT",
        ("B", "D"): "UNKNOWN",
        ("C", "D"): "VERIFIED_INDEPENDENT",
    }
    res = certified_independence_capacity(["A", "B", "C", "D"], pairs)
    assert res["lower_bound"] == 2
    assert res["upper_bound"] == 3
    assert res["bar_increment"] == 0

    # Refinement monotonicity: resolving A-C as independent cannot widen [L, U]
    pairs_ind = dict(pairs)
    pairs_ind[("A", "C")] = "VERIFIED_INDEPENDENT"
    res_ind = certified_independence_capacity(["A", "B", "C", "D"], pairs_ind)
    assert res_ind["lower_bound"] >= res["lower_bound"]
    assert res_ind["upper_bound"] <= res["upper_bound"]

    # Resolving A-C as dependent cannot widen [L, U]
    pairs_dep = dict(pairs)
    pairs_dep[("A", "C")] = "DEPENDENT"
    res_dep = certified_independence_capacity(["A", "B", "C", "D"], pairs_dep)
    assert res_dep["lower_bound"] >= res["lower_bound"]
    assert res_dep["upper_bound"] <= res["upper_bound"]


def test_eg_alg_11b_refbreak_worked_example() -> None:
    r1 = reference_sign_breakdown_radius(0.12, [0.6, 0.8], epsilon=0.10, hessian_bound_m=0.0)
    assert math.isclose(r1["affine_breakdown_radius"], 0.12, rel_tol=1e-9)
    assert r1["sign_status"] == "STABLE"
    assert math.isclose(r1["attainable_interval"][0], 0.02, abs_tol=1e-9)

    rb = reference_sign_breakdown_radius(0.12, [0.6, 0.8], epsilon=0.12)
    assert rb["sign_status"] == "BOUNDARY"

    ru = reference_sign_breakdown_radius(0.12, [0.6, 0.8], epsilon=0.15)
    assert ru["sign_status"] == "UNRESOLVED"

    rm = reference_sign_breakdown_radius(0.12, [0.6, 0.8], hessian_bound_m=2.0)
    assert math.isclose(rm["certified_radius"], 0.108276253, abs_tol=1e-6)


def test_eg_alg_12b_tres_worked_example() -> None:
    A = np.array([[1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    y = np.array([2.0, 1.0])
    B = 2.0
    r_sum = exact_target_resolution_interval(A, y, [1.0, 1.0, 0.0], B)
    assert np.allclose(r_sum["interval"], [2.0, 2.0], atol=1e-6)
    r_x3 = exact_target_resolution_interval(A, y, [0.0, 0.0, 1.0], B)
    assert np.allclose(r_x3["interval"], [1.0, 1.0], atol=1e-6)
    r_x1 = exact_target_resolution_interval(A, y, [1.0, 0.0, 0.0], B)
    assert np.allclose(r_x1["interval"], [0.292893, 1.707107], atol=1e-4)
    r_diff = exact_target_resolution_interval(A, y, [1.0, -1.0, 0.0], B)
    assert np.allclose(r_diff["interval"], [-1.414214, 1.414214], atol=1e-4)


def test_eg_alg_12c_nres_worked_example() -> None:
    A = np.diag([1.0, 0.01, 0.0])
    r1 = noise_aware_target_resolution(A, [1.0, 0.0, 0.0], bound_b=1.0, noise_eta=0.02)
    r2 = noise_aware_target_resolution(A, [0.0, 1.0, 0.0], bound_b=1.0, noise_eta=0.02)
    r3 = noise_aware_target_resolution(A, [0.0, 0.0, 1.0], bound_b=1.0, noise_eta=0.02)
    assert math.isclose(r1["optimal_radius"], 0.02, abs_tol=1e-4)
    assert r1["classification"] == "STRUCTURALLY_IDENTIFIED_AND_STABLE"
    assert math.isclose(r2["optimal_radius"], 1.0, abs_tol=1e-4)
    assert r2["classification"] == "STRUCTURALLY_IDENTIFIED_BUT_NOISE_LIMITED"
    assert math.isclose(r3["optimal_radius"], 1.0, abs_tol=1e-4)
    assert r3["classification"] == "STRUCTURALLY_UNIDENTIFIED"


def test_eg_alg_13b_assumption_gap_worked_example() -> None:
    res = interval_incompatibility_radius([(0.10, 0.18), (0.14, 0.22), (0.25, 0.31)])
    assert res["compatible"] is False
    assert math.isclose(res["uniform_conflict_radius"], 0.035, abs_tol=1e-9)
    assert math.isclose(res["minimum_relaxation_witness"], 0.215, abs_tol=1e-9)
    assert res["maximizing_conflict_pair"] == ["I_3", "I_1"]


def test_eg_alg_14b_minconflict_worked_example() -> None:
    # C1: -x <= -1, C2: -y <= -1, C3: x + y <= 1
    res = extract_minimal_convex_conflict([
        ("C1", [[-1.0, 0.0]], [-1.0]),
        ("C2", [[0.0, -1.0]], [-1.0]),
        ("C3", [[1.0, 1.0]], [1.0]),
    ])
    assert res["pairwise_consistency"] is True
    assert res["global_consistency"] is False
    assert res["minimal_conflict_size"] == 3
    assert res["conflict_witness"] == ["C1", "C2", "C3"]
    assert res["decision"] == "CONTRADICTORY_EVIDENCE"


def test_eg_alg_15b_minrefine_and_non_submodular_synergy() -> None:
    A = np.array([[1.0, 1.0, 0.0]])
    c = np.array([1.0, 0.0, 0.0])
    assert math.isclose(one_observation_refinement_gain(A, c, [0.0, 0.0, 1.0])["coverage_gain"], 0.0, abs_tol=1e-12)
    assert math.isclose(one_observation_refinement_gain(A, c, [1.0, -1.0, 0.0])["coverage_gain"], 0.5, abs_tol=1e-12)

    # Non-submodular synergy counterexample with M = 10
    syn = subset_refinement_gain([[1.0, 0.0, 0.0]], [0.0, 1.0, 0.0], [[0.0, 1.0, 10.0], [0.0, 1.0, -10.0]])
    assert math.isclose(syn["individual_gains"][0], 1.0 / 101.0, abs_tol=1e-6)
    assert math.isclose(syn["joint_gain"], 1.0, abs_tol=1e-9)
    assert syn["non_submodular_synergy"] is True
    assert math.isclose(syn["synergy_ratio"], 50.5, abs_tol=1e-3)


def test_eg_alg_16b_claim_meet_worked_example() -> None:
    policies = {
        "Data availability": ["Association", "Shared signal", "Causal interpretation"],
        "Method scope": ["Association", "Shared signal"],
        "Identification": ["Association", "Shared signal"],
        "Validation": ["Association"],
        "Governance": ["Association", "Shared signal", "Causal interpretation"],
    }
    universe = ["Association", "Shared signal", "Causal interpretation", "Clinical interpretation"]
    res = claim_ceiling_meet(policies, universe=universe)
    assert res["admissible_claims"] == ["Association"]
    assert len(res["denial_certificates"]["Shared signal"]) == 1
    assert len(res["denial_certificates"]["Causal interpretation"]) == 3
    assert len(res["denial_certificates"]["Clinical interpretation"]) == 5


def test_eg_alg_17_and_18_exclusion_cert_and_dependence_lp() -> None:
    alphas_5 = [0.01] * 5
    assert math.isclose(dependence_robust_exclusion_bound(alphas_5, 1)["upper_bound"], 0.05, abs_tol=1e-12)
    assert math.isclose(dependence_robust_exclusion_bound(alphas_5, 5)["upper_bound"], 0.01, abs_tol=1e-12)

    # Heterogeneous witness reliability: (0.01, 0.02, 0.20), k = 2
    markov = dependence_robust_exclusion_bound([0.01, 0.02, 0.20], 2)["upper_bound"]
    lp = exact_dependence_lp_bound([0.01, 0.02, 0.20], required_exclusions=2)
    assert math.isclose(markov, 0.115, abs_tol=1e-9)
    assert math.isclose(lp["sharp_upper_bound"], 0.030, abs_tol=1e-6)
    assert lp["dual_certificate_verified"] is True
    assert math.isclose(lp["dual_upper_bound"], 0.030, abs_tol=1e-6)


def test_eg_alg_19_jointset_worked_example() -> None:
    r = joint_law_ambiguity_certificate(0.80, 0.70, threshold=0.55)
    assert math.isclose(r["lower_bound"], 0.50, abs_tol=1e-9)
    assert math.isclose(r["upper_bound"], 0.70, abs_tol=1e-9)
    assert r["decision"] == "ABSTAIN"
    assert joint_law_ambiguity_certificate(0.80, 0.70, threshold=0.50)["decision"] == "SUPPORT"
    assert joint_law_ambiguity_certificate(0.80, 0.70, threshold=0.75)["decision"] == "REFUSE"


def test_eg_alg_20_metric_resolve_invariance_under_rescaling() -> None:
    A = np.array([[1.0, 1.0]])
    c = np.array([1.0, 0.0])
    G = np.eye(2)
    orig = metric_aware_target_coverage(A, c, G)
    assert math.isclose(orig["metric_aware_coverage"], 0.5, abs_tol=1e-9)

    for scale in (10.0, 100.0):
        T = np.diag([scale, 1.0])
        rescaled = metric_aware_target_coverage(A @ T, T.T @ c, T.T @ G @ T)
        assert math.isclose(rescaled["metric_aware_coverage"], 0.5, abs_tol=1e-9)
        assert rescaled["euclidean_coverage"] > 0.99


def test_eg_alg_21_urc_worked_example_and_invariance() -> None:
    A = np.diag([1.0, 0.01, 0.0])
    u1 = unified_resolution_certificate(A, [1.0, 0.0, 0.0], bound_b=1.0, noise_eta=0.02)
    u2 = unified_resolution_certificate(A, [0.0, 1.0, 0.0], bound_b=1.0, noise_eta=0.02)
    u3 = unified_resolution_certificate(A, [0.0, 0.0, 1.0], bound_b=1.0, noise_eta=0.02)
    assert math.isclose(u1["normalized_resolution_q"], 0.9996, abs_tol=1e-4)
    assert math.isclose(u2["normalized_resolution_q"], 0.0, abs_tol=1e-6)
    assert math.isclose(u3["normalized_resolution_q"], 0.0, abs_tol=1e-6)
    assert u1["bar_increment"] == 0 and u1["experimental"] is True
