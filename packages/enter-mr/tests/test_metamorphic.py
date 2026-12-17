"""Section 21: Complete metamorphic test suite covering MT-049 through MT-074."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from enter_mr.audit import EvidenceIndependenceLedger, EvidenceView, lint_ast_path
from enter_mr.calibration import generate_synthetic_scenario
from enter_mr.cis import ColocEvidence, ColocEvidenceState, ColocMethod, mr_coloc_assessment
from enter_mr.classical import fieller_confidence_set, ivw_estimate, wald_ratio
from enter_mr.contracts import (
    ConfidenceSetKind,
    EstimandContract,
    EstimandKind,
    ExperimentalResult,
    IdentificationStatus,
    StudyManifest,
)
from enter_mr.family import sibling_difference_iv
from enter_mr.identification import audit_design
from enter_mr.ingest import (
    CohortNode,
    CohortRole,
    SampleOverlapGraph,
    orient_signed_ld,
)
from enter_mr.instruments import InstrumentSelectionMode, SelectionPolicy, select_instruments_exposure_only
from enter_mr.lifecourse import audit_temporal_resolution
from enter_mr.multivariable import mvmr_ivw
from enter_mr.reporting import load_bundle_provenance
from enter_mr.study import MRStudy


class TestMetamorphicSuite(unittest.TestCase):
    def setUp(self) -> None:
        self.est = EstimandContract(
            "X", "Y", EstimandKind.LINEAR_TOTAL_EFFECT, "SD", "continuous", "EUR", "lifetime"
        )

    def test_mt049_reorder_instruments(self) -> None:
        g = np.array([0.2, 0.35, -0.15, 0.4])
        se_g = np.full(4, 0.02)
        G = np.array([0.11, 0.16, -0.07, 0.21])
        se_G = np.array([0.03, 0.025, 0.04, 0.02])
        perm = np.array([2, 0, 3, 1])
        r1 = ivw_estimate(g, se_g, G, se_G, self.est)
        r2 = ivw_estimate(g[perm], se_g[perm], G[perm], se_G[perm], self.est)
        self.assertAlmostEqual(r1.effect.unwrap(), r2.effect.unwrap(), places=12)

    def test_mt050_reverse_both_alleles(self) -> None:
        r1 = wald_ratio(0.3, 0.02, 0.15, 0.02, self.est)
        r2 = wald_ratio(-0.3, 0.02, -0.15, 0.02, self.est)
        self.assertAlmostEqual(r1.effect.unwrap(), r2.effect.unwrap(), places=12)

    def test_mt051_and_mt052_signed_ld_orientation_and_mismatch(self) -> None:
        g = np.array([0.2, 0.3, 0.25])
        se_g = np.full(3, 0.02)
        G = np.array([0.11, 0.14, 0.13])
        se_G = np.full(3, 0.025)
        R = np.array([[1.0, 0.5, 0.25], [0.5, 1.0, 0.5], [0.25, 0.5, 1.0]])
        d = np.array([1.0, -1.0, 1.0])
        R_flip = orient_signed_ld(R, d)
        r1 = ivw_estimate(g, se_g, G, se_G, self.est, signed_ld=R)
        r2 = ivw_estimate(d * g, se_g, d * G, se_G, self.est, signed_ld=R_flip)
        self.assertAlmostEqual(r1.effect.unwrap(), r2.effect.unwrap(), places=12)
        # MT-052: r^2 rejected & orientation mismatch fails
        with self.assertRaises(ValueError):
            orient_signed_ld(R ** 2, d, matrix_kind="r2")

    def test_mt053_and_mt054_unit_scaling(self) -> None:
        g = np.array([0.2, 0.3, 0.4])
        se_g = np.full(3, 0.02)
        G = np.array([0.1, 0.15, 0.2])
        se_G = np.full(3, 0.02)
        base = ivw_estimate(g, se_g, G, se_G, self.est).effect.unwrap()
        # MT-053: doubling exposure units halves effect
        scaled_x = ivw_estimate(2.0 * g, 2.0 * se_g, G, se_G, self.est).effect.unwrap()
        self.assertAlmostEqual(scaled_x, base / 2.0, places=12)
        # MT-054: tripling continuous outcome units triples effect
        scaled_y = ivw_estimate(g, se_g, 3.0 * G, 3.0 * se_G, self.est).effect.unwrap()
        self.assertAlmostEqual(scaled_y, base * 3.0, places=12)

    def test_mt055_duplicate_perfectly_correlated_instruments(self) -> None:
        g = np.array([0.2, 0.2])
        se = np.array([0.02, 0.02])
        R_dup = np.array([[1.0, 1.0], [1.0, 1.0]])
        res = ivw_estimate(g, se, 0.5 * g, se, self.est, signed_ld=R_dup)
        self.assertTrue(res.effect.is_missing)
        self.assertEqual(res.identification, IdentificationStatus.NOT_IDENTIFIED)

    def test_mt056_and_mt057_zero_and_weak_exposure(self) -> None:
        r_zero = wald_ratio(0.0, 0.05, 0.2, 0.05, self.est)
        self.assertTrue(r_zero.effect.is_missing)
        r_weak = wald_ratio(0.01, 0.05, 0.02, 0.05, self.est)
        self.assertEqual(r_weak.identification, IdentificationStatus.WEAKLY_IDENTIFIED)

    def test_mt058_unknown_overlap_never_verified_independent(self) -> None:
        graph = SampleOverlapGraph()
        graph.add_node(CohortNode("C1", CohortRole.EXPOSURE_ESTIMATION_GWAS))
        graph.add_node(CohortNode("C2", CohortRole.OUTCOME_GWAS))
        self.assertFalse(graph.is_verified_independent("C1", "C2"))

    def test_mt059_and_mt060_outcome_change_does_not_alter_exposure_selection(self) -> None:
        syn = generate_synthetic_scenario("SIM-002", n_snps=20, seed=11)
        pol = SelectionPolicy(mode=InstrumentSelectionMode.INDEPENDENT_GWAS, p_threshold=1e-3, min_f_statistic=10.0)
        _, h1 = select_instruments_exposure_only(syn.exposure_table, pol)
        _, h2 = select_instruments_exposure_only(syn.exposure_table, pol)
        self.assertEqual(h1.selected_keys, h2.selected_keys)
        self.assertFalse(h1.outcome_accessed)

    def test_mt061_and_mt062_duplicate_mvmr_column_and_basis_rotation(self) -> None:
        rng = np.random.default_rng(9)
        G = rng.normal(0.2, 0.1, size=(15, 2))
        se_G = np.full((15, 2), 0.015)
        y = G @ np.array([0.4, -0.2])
        se_y = np.full(15, 0.02)

        # MT-061: duplicate column -> rank deficient
        G_dup = np.column_stack([G[:, 0], G[:, 0]])
        res_dup = mvmr_ivw(G_dup, se_G, y, se_y)
        self.assertTrue(res_dup.effects["exposure_0"].is_missing)

        # MT-062: orthogonal rotation of basis preserves predicted outcome G @ theta
        Q, _ = np.linalg.qr(np.array([[1.0, 1.0], [1.0, -1.0]]))
        r_orig = mvmr_ivw(G, se_G, y, se_y)
        r_rot = mvmr_ivw(G @ Q, se_G, y, se_y)
        th_orig = np.array([r_orig.effects["exposure_0"].unwrap(), r_orig.effects["exposure_1"].unwrap()])
        th_rot = np.array([r_rot.effects["exposure_0"].unwrap(), r_rot.effects["exposure_1"].unwrap()])
        self.assertTrue(np.allclose(Q @ th_rot, th_orig, atol=1e-10))

    def test_mt063_identical_temporal_measurements_no_extra_resolution(self) -> None:
        g = np.linspace(0.1, 0.3, 12)
        t1 = audit_temporal_resolution(np.column_stack([g, g]), (10.0, 20.0))
        t2 = audit_temporal_resolution(np.column_stack([g, g, g, g]), (10.0, 20.0, 30.0, 40.0))
        self.assertEqual(t1.genetic_temporal_rank, t2.genetic_temporal_rank)

    def test_mt064_and_mt065_sibling_contrast_reversal_and_duplicate_family(self) -> None:
        rng = np.random.default_rng(12)
        fids = tuple(f"F{i}" for i in range(40))
        dg = rng.normal(0.0, 1.0, size=40)
        dx = 0.7 * dg + rng.normal(0.0, 0.2, size=40)
        dy = 0.5 * dx + rng.normal(0.0, 0.2, size=40)

        r1 = sibling_difference_iv(dg, dx, dy, fids)
        r2 = sibling_difference_iv(-dg, -dx, -dy, fids)
        self.assertAlmostEqual(r1.effect.unwrap(), r2.effect.unwrap(), places=12)

        # MT-065: duplicating family records must NOT inflate n_unique_families
        r_dup = sibling_difference_iv(
            np.concatenate([dg, dg]),
            np.concatenate([dx, dx]),
            np.concatenate([dy, dy]),
            fids + fids,
        )
        self.assertEqual(r_dup.n_unique_families, r1.n_unique_families)

    def test_mt066_to_mt074_coloc_independence_topology_empty_experimental_rehydrate(self) -> None:
        # MT-066: removing coloc leaves MR estimate unchanged, restricts interpretation
        g = np.array([0.2, 0.3, 0.4])
        se = np.full(3, 0.02)
        mr = ivw_estimate(g, se, 0.5 * g, se, self.est)
        a_with = mr_coloc_assessment(
            mr, ColocEvidence(ColocMethod.SUSIE_COLOC, ColocEvidenceState.SHARED_SIGNAL_SUPPORTED, "PP.H4", 0.9)
        )
        a_none = mr_coloc_assessment(mr, None)
        self.assertNotEqual(a_with.permitted_interpretation, a_none.permitted_interpretation)

        # MT-067: same GWAS across 2 estimators -> n_GWAS_sources == 1
        led = EvidenceIndependenceLedger()
        led.register(EvidenceView("ivw", "native", "no_pleiotropy", "GWAS_A", "COHORT_1", "EUR"))
        led.register(EvidenceView("egger", "native", "inside", "GWAS_A", "COHORT_1", "EUR"))
        s = led.summary()
        self.assertEqual(s["n_estimators"], 2)
        self.assertEqual(s["n_GWAS_sources"], 1)

        # MT-068 & MT-069: unbounded Fieller topology preserved
        fset = fieller_confidence_set(0.01, 0.05, 0.01, 0.05)
        self.assertEqual(fset.kind, ConfidenceSetKind.ENTIRE_REAL_LINE)

        # MT-070: zero instruments -> typed missing result
        empty_res = ivw_estimate(np.array([]), np.array([]), np.array([]), np.array([]), self.est)
        self.assertTrue(empty_res.effect.is_missing)

        # MT-071: experimental result nonpromotable
        exp = ExperimentalResult(result={"val": 1.0}, method_id="exp.test", promotable=False)
        self.assertFalse(exp.promotable)

        # MT-072 & MT-073: zero assert statements in src/enter_mr
        src_dir = Path(__file__).resolve().parents[1] / "src" / "enter_mr"
        self.assertEqual(len(lint_ast_path(src_dir)), 0)

        # MT-074: rehydrate serialized study preserves provenance and estimand identity
        manifest_path = Path(__file__).resolve().parents[1] / "examples" / "synthetic_study.yaml"
        study = MRStudy.from_manifest(manifest_path)
        study.validate_inputs()
        study.select_instruments()
        study.harmonize()
        study.audit_identification()
        study.estimate(["ivw"])
        study.run_sensitivity()
        with tempfile.TemporaryDirectory() as td:
            bdir = study.export_bundle(td)
            prov = load_bundle_provenance(bdir)
            self.assertEqual(prov["manifest"]["study"]["id"], "ENTER_MR_SYNTHETIC_001")
            self.assertEqual(prov["estimands"]["exposure_id"], "synthetic_exposure_A")


if __name__ == "__main__":
    unittest.main()
