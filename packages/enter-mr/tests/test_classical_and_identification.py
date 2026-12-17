"""Tests for Stage 2 identification, Stage 3 classical/weak MR, Stage 6 MVMR/mediation, and EPSF."""

import unittest

import numpy as np

from enter_mr.classical import (
    anderson_rubin_test,
    egger_regression,
    fieller_confidence_set,
    ivw_estimate,
    wald_ratio,
    weighted_median,
    weighted_mode,
)
from enter_mr.contracts import ConfidenceSetKind, EstimandContract, EstimandKind, IdentificationStatus
from enter_mr.identification import audit_design, check_contrast_identifiability
from enter_mr.multivariable import mvmr_ivw, two_step_mediation
from enter_mr.sensitivity import compute_pleiotropy_frontier


class TestClassicalAndIdentification(unittest.TestCase):
    def setUp(self) -> None:
        self.est = EstimandContract(
            "X", "Y", EstimandKind.LINEAR_TOTAL_EFFECT, "SD", "continuous", "EUR", "lifetime"
        )

    def test_wald_and_fieller_topologies(self) -> None:
        strong = wald_ratio(0.4, 0.02, 0.2, 0.02, self.est)
        self.assertAlmostEqual(strong.effect.unwrap(), 0.5, places=10)
        self.assertEqual(strong.confidence_set.kind, ConfidenceSetKind.BOUNDED)

        zero_exp = wald_ratio(0.0, 0.05, 0.1, 0.05, self.est)
        self.assertTrue(zero_exp.effect.is_missing)
        self.assertEqual(zero_exp.identification, IdentificationStatus.NOT_IDENTIFIED)

        weak_entire = fieller_confidence_set(0.01, 0.05, 0.01, 0.05)
        self.assertEqual(weak_entire.kind, ConfidenceSetKind.ENTIRE_REAL_LINE)

        weak_disc = fieller_confidence_set(0.01, 0.05, 0.50, 0.05)
        self.assertEqual(weak_disc.kind, ConfidenceSetKind.DISCONNECTED)

    def test_ivw_egger_median_mode_and_ar(self) -> None:
        rng = np.random.default_rng(42)
        g = rng.uniform(0.1, 0.3, size=25)
        se_g = np.full(25, 0.015)
        G = 0.4 * g
        se_G = np.full(25, 0.02)

        ivw = ivw_estimate(g, se_g, G, se_G, self.est, mode="fixed")
        self.assertAlmostEqual(ivw.effect.unwrap(), 0.4, places=10)

        egg = egger_regression(g, se_g, G, se_G, self.est)
        self.assertAlmostEqual(egg.effect.unwrap(), 0.4, places=8)

        med = weighted_median(g, se_g, G, se_G, self.est, n_boot=100, seed=1)
        self.assertAlmostEqual(med.effect.unwrap(), 0.4, places=8)

        mode = weighted_mode(g, se_g, G, se_G, self.est, n_boot=80, seed=1)
        self.assertAlmostEqual(mode.effect.unwrap(), 0.4, places=2)

        ar = anderson_rubin_test(g, se_g, G, se_G, null_value=0.4)
        self.assertEqual(ar.confidence_set.kind, ConfidenceSetKind.BOUNDED)
        self.assertTrue(ar.confidence_set.contains(0.4))

    def test_mvmr_rank_deficiency_and_contrasts(self) -> None:
        g1 = np.array([0.2, 0.3, 0.4, 0.5, 0.6])
        G_collinear = np.column_stack([g1, g1])
        se_G = np.full_like(G_collinear, 0.02)
        y = 0.7 * g1
        se_y = np.full(5, 0.02)

        ident = audit_design(G_collinear, se_G, exposure_names=("ProtA", "ProtB"))
        self.assertEqual(ident.status, IdentificationStatus.NOT_IDENTIFIED)
        self.assertEqual(ident.rank_report.numerical_rank, 1)

        cert = check_contrast_identifiability(
            G_collinear,
            {"joint_sum": np.array([1.0, 1.0]), "diff_A_minus_B": np.array([1.0, -1.0])},
        )
        by_lbl = {c.label: c.estimable for c in cert.contrasts}
        self.assertTrue(by_lbl["joint_sum"])
        self.assertFalse(by_lbl["diff_A_minus_B"])

        mvmr = mvmr_ivw(G_collinear, se_G, y, se_y, exposure_names=("ProtA", "ProtB"))
        self.assertTrue(mvmr.effects["ProtA"].is_missing)
        self.assertTrue(mvmr.effects["ProtB"].is_missing)

    def test_mediation_unstable_denominator_and_epsf(self) -> None:
        med = two_step_mediation(0.3, 0.05, 0.4, 0.05, total_effect=0.01, total_se=0.10)
        self.assertTrue(med.proportion_mediated.is_missing)

        front = compute_pleiotropy_frontier(np.array([0.2, 0.4]), np.array([0.1, 0.2]), delta=0.02)
        self.assertTrue(front.is_nonempty)
        self.assertTrue(front.effect_sign_identified)
        self.assertFalse(front.is_confidence_set)


if __name__ == "__main__":
    unittest.main()
