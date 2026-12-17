"""Tests for Stage 4 robust adapters, Stage 5 cis-MR, Stage 7 nonlinear, Stage 8 lifecourse, Stage 9 family, and multiplicity."""

import unittest

import numpy as np

from enter_mr.cis import (
    AssociationRepresentation,
    CisMRStudy,
    ColocEvidence,
    ColocEvidenceState,
    ColocMethod,
    LocalLDMatrix,
    mr_coloc_assessment,
    pc_gmm,
    pca_ivw,
)
from enter_mr.classical import ivw_estimate
from enter_mr.contracts import EstimandContract, EstimandKind, MissingReason
from enter_mr.family import compare_population_vs_within_family, sibling_difference_iv
from enter_mr.lifecourse import audit_temporal_resolution
from enter_mr.multioutcome import adjust_multiplicity
from enter_mr.nonlinear import doubly_ranked_nonlinear_mr, residual_nonlinear_mr_benchmark
from enter_mr.robust import debiased_ivw, run_cause_adapter, run_mr_cml_reference


class TestCisAndAdvanced(unittest.TestCase):
    def setUp(self) -> None:
        self.est = EstimandContract(
            "PROT", "DISEASE", EstimandKind.MOLECULAR_PROXY_EFFECT, "SD", "log_or", "EUR", "lifetime"
        )

    def test_cis_pca_ivw_pc_gmm_and_coloc_bridge(self) -> None:
        idx = np.arange(6)
        R = 0.6 ** np.abs(idx[:, None] - idx[None, :])
        ld = LocalLDMatrix(
            matrix=R,
            variant_keys=tuple(f"v{i}" for i in range(6)),
            population="EUR",
            sample_size=10_000,
            genome_build="GRCh38",
        )
        g = np.array([0.20, 0.18, 0.16, 0.14, 0.12, 0.10])
        se_g = np.full(6, 0.02)
        G = 0.5 * g
        se_G = np.full(6, 0.025)

        study = CisMRStudy(g, se_g, G, se_G, ld, self.est)
        audit = study.validate_ld()
        self.assertFalse(audit["has_material_negative_eigenvalues"])
        res = study.estimate(["generalized_ivw", "pca_ivw", "pc_gmm"])
        self.assertAlmostEqual(res["generalized_ivw"].effect.unwrap(), 0.5, places=8)
        self.assertAlmostEqual(res["pca_ivw"].effect.unwrap(), 0.5, places=6)
        self.assertAlmostEqual(res["pc_gmm"].effect.unwrap(), 0.5, places=3)

        # MR-605: mixing representations rejected
        with self.assertRaises(ValueError):
            pca_ivw(g, se_g, G, se_G, ld, self.est, representation=AssociationRepresentation.JOINT)

        # MR-607: Colocalization != Causal mediation
        coloc = ColocEvidence(ColocMethod.SUSIE_COLOC, ColocEvidenceState.SHARED_SIGNAL_SUPPORTED, "PP.H4", 0.92)
        assess = mr_coloc_assessment(res["generalized_ivw"], coloc)
        self.assertFalse(assess.colocalization_proves_mediation)
        self.assertIn("Compatible", assess.permitted_interpretation)

    def test_robust_reference_adapters_honest_missingness(self) -> None:
        g = np.array([0.2, 0.3, 0.4, 0.5])
        se = np.full(4, 0.02)
        divw = debiased_ivw(g, se, 0.5 * g, se, self.est)
        self.assertTrue(divw.effect.is_observed)

        cml = run_mr_cml_reference(g, se, 0.5 * g, se, self.est)
        self.assertTrue(cml.effect.is_missing)
        self.assertEqual(cml.effect.reason, MissingReason.REFERENCE_BACKEND_UNAVAILABLE)

        with self.assertRaises(ValueError):
            run_cause_adapter(self.est, n_genome_wide_variants=50)

    def test_nonlinear_lifecourse_family_and_multiplicity(self) -> None:
        rng = np.random.default_rng(7)
        n = 500
        g = rng.normal(0.0, 1.0, size=n)
        x = 0.5 * g + rng.normal(0.0, 1.0, size=n)
        y = 0.4 * x + rng.normal(0.0, 1.0, size=n)

        dr = doubly_ranked_nonlinear_mr(g, x, y, n_strata=5)
        self.assertEqual(dr.status_label, "RANK_PRESERVATION_UNRESOLVED")
        self.assertEqual(len(dr.strata), 5)

        res_leg = residual_nonlinear_mr_benchmark(g, x, y, n_strata=5)
        self.assertEqual(res_leg.status_label, "LEGACY_ASSUMPTION_SENSITIVE")

        # Lifecourse temporal resolution
        g_base = rng.uniform(0.1, 0.3, size=10)
        traj = np.column_stack([g_base, g_base, g_base])
        temp = audit_temporal_resolution(traj, (10.0, 20.0, 30.0))
        self.assertEqual(temp.genetic_temporal_rank, 1)
        self.assertTrue(temp.unresolved_time_windows)

        # Within-family sibling IV
        fids = tuple(f"fam_{i}" for i in range(60))
        dg = rng.normal(0.0, 1.0, size=60)
        dx = 0.6 * dg + rng.normal(0.0, 0.3, size=60)
        dy = 0.5 * dx + rng.normal(0.0, 0.3, size=60)
        sib = sibling_difference_iv(dg, dx, dy, fids)
        self.assertEqual(sib.n_unique_families, 60)
        self.assertTrue(sib.effect.is_observed)
        comp = compare_population_vs_within_family(0.55, 0.05, sib.effect.unwrap(), sib.family_clustered_se.unwrap())
        self.assertIn(comp.interpretation_state, {"DESIGN_CONCORDANT", "POPULATION_ESTIMATE_LARGER", "WITHIN_FAMILY_ESTIMATE_LARGER", "INSUFFICIENT_WITHIN_FAMILY_POWER"})

        # Multiplicity
        mult = adjust_multiplicity([0.001, 0.04, 0.5], family_id="fam1", method="holm")
        self.assertAlmostEqual(mult.adjusted_p_values[0], 0.003)


if __name__ == "__main__":
    unittest.main()
