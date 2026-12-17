"""Comprehensive v1.0.0 verification suite covering ENTER-MR Plan v2.0 (MR-400 through MR-474)."""

from __future__ import annotations

import json
import pathlib
import shutil
import tempfile
import unittest

import numpy as np

from enter_mr import __version__
from enter_mr._compat import (
    EXTRA_STATUS_REGISTRY,
    SiblingParticipationStatus,
    inspect_sibling_ecosystem,
)
from enter_mr.audit.evidence_ledger import (
    EvidenceIndependenceLedger,
    EvidenceView,
    PrimaryEvidenceIdentity,
)
from enter_mr.audit.gates import GateStatus, rollup_release_gates, run_release_gates
from enter_mr.audit.linter import (
    RULE_ENFORCEMENT_LAYERS,
    lint_ast_path,
    lint_markdown_claims,
    lint_result_bundle,
)
from enter_mr.calibration.synthetic import (
    SCENARIO_REGISTRY,
    UnsupportedScenarioError,
    derive_stream_seed,
    generate_synthetic_scenario,
    run_null_calibration,
)
from enter_mr.contracts.assumptions import (
    AssumptionLedger,
    MethodAssumptionRegistry,
)
from enter_mr.contracts.estimand import EstimandContract, EstimandKind
from enter_mr.contracts.identification import IdentificationStatus
from enter_mr.contracts.manifest import (
    StudyManifest,
    StudyMode,
    UnsupportedStudyModeError,
)
from enter_mr.contracts.missingness import Lifted
from enter_mr.contracts.obligations import (
    IdentificationClosureLedger,
    OperationalCheckProgress,
    build_default_obligations,
)
from enter_mr.contracts.results import ExecutionWitness, ImplementationKind
from enter_mr.identification.equivalence import (
    DiagnosticStatus,
    construct_equivalence_witness,
)
from enter_mr.identification.geometry import check_contrast_identifiability
from enter_mr.ingest.covariance import (
    CovarianceKind,
    CovarianceOrigin,
    JointAssociationCovariance,
    UnknownOverlapPolicy,
)
from enter_mr.multioutcome.multiplicity import HypothesisFamily, adjust_multiplicity
from enter_mr.reference.comparison import (
    ReferenceComparisonArtifact,
    evaluate_reference_artifact,
)
from enter_mr.registry.methods import (
    METHOD_REGISTRY,
    get_validation_record,
    verify_registry_completeness,
)
from enter_mr.reporting.bundle import verify_study_bundle
from enter_mr.reporting.strobe import build_strobe_mr_checklist
from enter_mr.robust.adapters import (
    CMLResult,
    convert_cml_to_mr_result,
    run_mr_cml_reference,
)
from enter_mr.study import MRStudy
from enter_mr.workflow.compare import DeltaKind, compare_study_bundles
from enter_mr.workflow.planner import compile_execution_plan
from enter_mr.workflow.replay import ReplayStatus, replay_study_bundle


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _sample_estimand() -> EstimandContract:
    return EstimandContract(
        exposure_id="LDL_C",
        outcome_id="CAD",
        estimand_kind=EstimandKind.LINEAR_TOTAL_EFFECT,
        exposure_unit="standard_deviation",
        outcome_unit="log_odds",
        population_id="EUR",
        time_horizon="lifetime_genetic_proxy",
    )


def _base_manifest_dict(mode: str = "empirical") -> dict:
    return {
        "schema_version": "1.0",
        "study": {"id": "TEST_STUDY_001", "mode": mode, "bar_increment": 0},
        "estimand": {
            "type": "linear_total_effect",
            "exposure": "X",
            "outcome": "Y",
            "exposure_scale": "standard_deviation",
            "outcome_scale": "continuous",
            "population": "EUR",
        },
        "execution": {"seed": 7},
    }


class TestEnterMRv100Plan(unittest.TestCase):
    """Verify P0/P1 invariants, metamorphic properties, and negative controls for v1.0.0."""

    def test_version_compat_terminology_and_extras(self) -> None:
        self.assertEqual(__version__, "1.0.0")
        eco = inspect_sibling_ecosystem(probe=True)
        self.assertEqual(eco["enter-magma"]["candidate_floor"], "1.0.0")
        expected_core_status = (
            SiblingParticipationStatus.PROBE_EXECUTED.value
            if eco["enter-core"]["installed"]
            else SiblingParticipationStatus.NOT_INSTALLED.value
        )
        self.assertEqual(
            eco["enter-core"]["participation_status"],
            expected_core_status,
        )
        self.assertEqual(EXTRA_STATUS_REGISTRY["bayes"]["status"], "RESERVED")
        self.assertEqual(
            EXTRA_STATUS_REGISTRY["reference"]["status"], "EXTERNAL_RUNTIME_REQUIRED"
        )
        crosswalk = (REPO_ROOT / "docs" / "ENTER_COMPANION_CROSSWALK.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Imported-Datum-Measure-A", crosswalk)
        self.assertNotIn("Host-C-Measure-A", crosswalk)

    def test_mr405_empirical_mode_refuses_silent_synthetic_fallback(self) -> None:
        raw_missing = _base_manifest_dict("empirical")
        raw_missing["inputs"] = {
            "exposure_path": "does_not_exist_x.tsv",
            "outcome_path": "does_not_exist_y.tsv",
        }
        bad_manifest = StudyManifest.from_dict(raw_missing)
        self.assertEqual(bad_manifest.study_mode, StudyMode.EMPIRICAL)
        with self.assertRaises((FileNotFoundError, ValueError)):
            MRStudy(bad_manifest, manifest_dir=REPO_ROOT)

        raw_bad_mode = _base_manifest_dict("magic_mode")
        with self.assertRaises(UnsupportedStudyModeError):
            StudyManifest.from_dict(raw_bad_mode)

    def test_mr405_empirical_end_to_end_replay_and_bundle_negative_controls(self) -> None:
        manifest_path = REPO_ROOT / "examples" / "empirical_study.json"
        manifest = StudyManifest.from_file(manifest_path)
        self.assertEqual(manifest.study_mode, StudyMode.EMPIRICAL)
        plan = compile_execution_plan(manifest)
        self.assertEqual(plan.study_mode, StudyMode.EMPIRICAL)
        self.assertEqual(plan.manifest_sha256, manifest.sha256())

        study = MRStudy.from_manifest(manifest_path)
        study.validate_inputs()
        study.select_instruments()
        study.harmonize()
        study.audit_identification()
        study.estimate()
        study.run_sensitivity()

        with tempfile.TemporaryDirectory() as tmp:
            bundle_dir = pathlib.Path(tmp) / "emp_bundle"
            study.export_bundle(bundle_dir)

            # J1/J2/J3 verification passes on untouched bundle
            ok, errs = verify_study_bundle(bundle_dir)
            self.assertTrue(ok, f"Unexpected bundle errors: {errs}")

            # Genuine numerical replay passes with 0 diff
            rep = replay_study_bundle(bundle_dir, mode="numerical", manifest_dir=manifest_path.parent)
            self.assertEqual(rep.status, ReplayStatus.NUMERICALLY_REPRODUCED)
            self.assertTrue(rep.replayed)
            self.assertLessEqual(rep.max_abs_diff, 1e-12)

            # Bundle lint passes
            lint_issues = lint_result_bundle(bundle_dir)
            self.assertEqual(lint_issues, [])

            # Offline Scientific Companion HTML has zero <script> tags and includes SVG
            companion_html = (bundle_dir / "report.html").read_text(
                encoding="utf-8"
            )
            self.assertNotIn("<script", companion_html.lower())
            self.assertIn("<svg", companion_html.lower())

            # Negative control 1 (J2): unlisted file detected
            extra = bundle_dir / "unlisted_tamper.txt"
            extra.write_text("tamper", encoding="utf-8")
            ok_extra, errs_extra = verify_study_bundle(bundle_dir)
            self.assertFalse(ok_extra)
            self.assertTrue(
                any("unlisted" in e.lower() or "extra" in e.lower() for e in errs_extra)
            )
            extra.unlink()

            # Negative control 2 (J2): modified byte fails checksum
            res_path = bundle_dir / "estimator_results.json"
            orig_bytes = res_path.read_bytes()
            data = json.loads(orig_bytes.decode("utf-8"))
            if "ivw" in data and isinstance(data["ivw"], dict):
                data["ivw"]["effect"]["value"] = 999.0
            elif "results" in data and "ivw" in data["results"]:
                data["results"]["ivw"]["effect"]["value"] = 999.0
            res_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            ok_mod, _ = verify_study_bundle(bundle_dir)
            self.assertFalse(ok_mod)

            # Negative control 3: numerical replay detects tampered estimate
            rep_tampered = replay_study_bundle(bundle_dir, mode="numerical", manifest_dir=manifest_path.parent)
            self.assertNotEqual(rep_tampered.status, ReplayStatus.NUMERICALLY_REPRODUCED)

            # Restore and test bundle comparison
            res_path.write_bytes(orig_bytes)
            bundle_dir_2 = pathlib.Path(tmp) / "emp_bundle_copy"
            shutil.copytree(bundle_dir, bundle_dir_2)
            diff_same = compare_study_bundles(bundle_dir, bundle_dir_2)
            self.assertEqual(diff_same.deltas, ())

    def test_mr406_cml_isolation_and_method_indexed_assumptions(self) -> None:
        est = _sample_estimand()
        # 1. Unavailable reference backend returns typed MISSING (never IVW fallback)
        cml_missing = run_mr_cml_reference(
            gamma=np.array([0.1, 0.12, 0.15]),
            se_gamma=np.array([0.02, 0.02, 0.02]),
            Gamma=np.array([0.04, 0.05, 0.06]),
            se_Gamma=np.array([0.02, 0.02, 0.02]),
            estimand=est,
        )
        self.assertTrue(cml_missing.effect.is_missing)
        
        # 2. Isolated conversion does not borrow IVW intervals or assumptions
        witness = ExecutionWitness(
            operation="mr_cml",
            requested_backend="official_r_MRcML",
            resolved_backend="MRcML-0.0.0.9000",
            execution_status="EXECUTED",
            fallback_used=False,
            input_digest="deadbeef",
            output_digest="cafebabe",
        )
        cml_obs = CMLResult(
            effect=Lifted.observed(0.42),
            uncertainty=Lifted.observed(0.07),
            selected_invalid_count=1,
            selection_criterion="BIC",
            invalid_instrument_label="selected_invalid_by_model",
            perturbation_success_rate=1.0,
            convergence="converged",
            implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
            execution_witness=witness,
        )
        converted = convert_cml_to_mr_result(
            cml_obs,
            estimand=est,
            identification=IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS,
        )
        self.assertEqual(converted.method_id, "mr_cml")
        self.assertAlmostEqual(float(converted.effect.unwrap()), 0.42, places=6)
        self.assertAlmostEqual(float(converted.standard_error.unwrap()), 0.07, places=6)
        self.assertNotEqual(
            converted.assumptions.to_dict(), AssumptionLedger.default_classical().to_dict()
        )

        # 3. Method-indexed assumption registry prevents cross-contamination
        reg = MethodAssumptionRegistry()
        reg.register("ivw", AssumptionLedger.default_classical())
        reg.register("mr_cml", AssumptionLedger.default_cml())
        reg_d = reg.to_dict()
        methods_map = reg_d.get("methods", reg_d)
        self.assertIn("ivw", methods_map)
        self.assertIn("mr_cml", methods_map)
        self.assertNotEqual(methods_map["ivw"], methods_map["mr_cml"])

    def test_mr407_unknown_overlap_policies_and_residual_variance(self) -> None:
        cov = JointAssociationCovariance(
            kind=CovarianceKind.DENSE,
            sigma_x=np.diag([0.02**2, 0.03**2]),
            sigma_y=np.diag([0.03**2, 0.04**2]),
            sigma_xy=np.diag([0.2 * 0.02 * 0.03, 0.2 * 0.03 * 0.04]),
            origin=CovarianceOrigin.EMPIRICALLY_ESTIMATED,
        )
        rv = cov.residual_variance(theta=0.5)
        self.assertTrue(np.all(np.diag(rv) > 0.0))

        self.assertEqual(UnknownOverlapPolicy.FAIL_CLOSED.value, "fail_closed")
        self.assertEqual(
            UnknownOverlapPolicy.RESTRICT_INTERPRETATION.value,
            "restrict_interpretation",
        )
        self.assertEqual(
            UnknownOverlapPolicy.REGISTERED_SENSITIVITY_ANALYSIS.value,
            "registered_sensitivity_analysis",
        )

        # Study with unknown overlap and fail_closed refuses estimation
        raw_fc = _base_manifest_dict("synthetic_validation")
        raw_fc["sample_overlap"] = {
            "state": "unknown_overlap",
            "unknown_policy": "fail_closed",
        }
        study_fc = MRStudy(StudyManifest.from_dict(raw_fc))
        study_fc.validate_inputs()
        study_fc.select_instruments()
        with self.assertRaises(ValueError):
            study_fc.harmonize()

    def test_mr419_mr422_registry_completeness_and_reference_artifact(self) -> None:
        self.assertIn("debiased_ivw", METHOD_REGISTRY)
        ok, missing = verify_registry_completeness(list(METHOD_REGISTRY.keys()))
        self.assertTrue(ok, f'Incomplete registry entries: {missing}')
        self.assertEqual(missing, [])
        rec = get_validation_record("debiased_ivw")
        self.assertEqual(rec.method_id, "debiased_ivw")

        ref_art = ReferenceComparisonArtifact(
            method_id="ivw",
            candidate_version="1.0.0",
            reference_software="MendelianRandomization",
            reference_version="0.10.0",
            candidate_digest="abc123",
            reference_digest="def456",
            fixture_digest="fix789",
            parameter_digest="par000",
            n_expected=10,
            n_compared=10,
            n_missing=0,
            n_failed=0,
            tolerance_policy="abs_tol=1e-6",
        )
        eval_ok, eval_detail = evaluate_reference_artifact(ref_art)
        self.assertTrue(eval_ok, eval_detail)

    def test_mr425_48_simulation_scenarios_and_deterministic_seeds(self) -> None:
        self.assertEqual(len(SCENARIO_REGISTRY), 48)
        for idx in range(1, 49):
            sid = f"SIM-{idx:03d}"
            self.assertIn(sid, SCENARIO_REGISTRY)
        ds = generate_synthetic_scenario("SIM-001", seed=42)
        self.assertGreater(len(ds.exposure_table.records), 0)
        with self.assertRaises(UnsupportedScenarioError):
            generate_synthetic_scenario("SIM-999", seed=42)

        s1 = derive_stream_seed(42, "SIM-001", 0)
        s2 = derive_stream_seed(42, "SIM-001", 0)
        s3 = derive_stream_seed(42, "SIM-001", 1)
        s4 = derive_stream_seed(42, "SIM-002", 0)
        self.assertEqual(s1, s2)
        self.assertNotEqual(s1, s3)
        self.assertNotEqual(s1, s4)

    def test_mr427_mr428_mr432_geometry_equivalence_and_multiplicity(self) -> None:
        # Rank-deficient MVMR matrix: col 2 == col 1
        G = np.array([[0.1, 0.1], [0.2, 0.2], [0.3, 0.3], [0.4, 0.4]])
        res_sum = check_contrast_identifiability(G, np.array([1.0, 1.0]))
        res_diff = check_contrast_identifiability(G, np.array([1.0, -1.0]))
        self.assertTrue(res_sum.is_estimable)
        self.assertFalse(res_diff.is_estimable)

        wit = construct_equivalence_witness(
            gamma=np.array([0.1, 0.2, 0.3]),
            Gamma=np.array([0.05, 0.10, 0.15]),
            reference_theta=0.5,
            alternative_theta=0.0,
        )
        self.assertEqual(wit.alternative_theta, 0.0)
        self.assertTrue(
            np.allclose(wit.alternative_direct_effect, np.array([0.05, 0.10, 0.15]))
        )
        self.assertIsInstance(DiagnosticStatus.DETECTED, DiagnosticStatus)

        fam = HypothesisFamily(
            family_id="fam_cardio",
            estimand_ids=("H1", "H2", "H3", "H4"),
            primary_methods=("ivw",),
            adjustment_method="bh",
        )
        adj = adjust_multiplicity(
            p_values=[0.01, 0.04],
            family_id=fam.family_id,
            method="bh",
            hypothesis_ids=("H1", "H2"),
            registered_family_size=len(fam.estimand_ids),
        )
        self.assertEqual(adj.n_hypotheses, 4)
        self.assertGreaterEqual(adj.adjusted_p_values[0], 0.01)

    def test_mr451_mr464_mr465_obligations_evidence_dedup_and_strobe(self) -> None:
        obligations = build_default_obligations(
            overlap_verified=False,
            reference_validated=False,
            calibration_passed=False,
            weak_iv_run=True,
            independent_replications=0,
            has_heterogeneity_diagnostic=True,
        )
        self.assertEqual(len(obligations), 7)
        self.assertEqual(obligations[0].obligation_id, "OBL-01")
        ledger = IdentificationClosureLedger(
            operational_checks=(
                OperationalCheckProgress(
                    label="standalone_gates",
                    completed=7,
                    total=10,
                    status="PARTIAL_UNVERIFIED",
                ),
            ),
            obligations=obligations,
        )
        d = ledger.to_dict()
        self.assertFalse(d["causal_certainty_percentage_computed"])
        self.assertEqual(len(d["obligations"]), 7)

        # Duplicate primary evidence content hash must not inflate independent count
        ev_id1 = PrimaryEvidenceIdentity(
            dataset_id="GWAS_A",
            release_id="r1",
            phenotype_id="LDL",
            cohort_ids=("UKB",),
            sample_definition_hash="samp1",
            summary_statistics_hash="abc123",
            overlap_status="verified_independence",
        )
        ev_id2 = PrimaryEvidenceIdentity(
            dataset_id="GWAS_A_COPY",
            release_id="r1",
            phenotype_id="LDL",
            cohort_ids=("UKB",),
            sample_definition_hash="samp1",
            summary_statistics_hash="abc123",
            overlap_status="verified_independence",
        )
        ev_id3 = PrimaryEvidenceIdentity(
            dataset_id="GWAS_B",
            release_id="r2",
            phenotype_id="LDL",
            cohort_ids=("FINNGEN",),
            sample_definition_hash="samp2",
            summary_statistics_hash="def456",
            overlap_status="verified_independence",
        )
        ev_ledger = EvidenceIndependenceLedger()
        ev_ledger.register(
            EvidenceView("ivw", "native", "no_pleiotropy", "GWAS_A", "UKB", "EUR", False, ev_id1)
        )
        ev_ledger.register(
            EvidenceView("egger", "native", "inside", "GWAS_A_COPY", "UKB", "EUR", False, ev_id2)
        )
        ev_ledger.register(
            EvidenceView("ivw", "native", "no_pleiotropy", "GWAS_B", "FINNGEN", "EUR", True, ev_id3)
        )
        summary = ev_ledger.summary()
        self.assertEqual(summary["n_GWAS_sources"], 2)
        self.assertEqual(summary["n_verified_independent_datasets"], 2)

        strobe = build_strobe_mr_checklist(
            has_estimand=True,
            has_harmonization=True,
            has_identification=True,
            has_estimators=True,
            has_sensitivity=True,
            has_overlap_verified=False,
        )
        self.assertEqual(len(strobe["items"]), 20)
        self.assertTrue(
            any(item.get("human_review_required") for item in strobe["items"])
        )

    def test_mr403_mr404_mr414_mr415_gates_fail_honestly_without_artifacts(self) -> None:
        gates_default = run_release_gates(src_root=REPO_ROOT / "src" / "enter_mr")
        rollup = rollup_release_gates(gates_default)
        by_id = {g.gate_id: g for g in gates_default}
        self.assertEqual(by_id["E"].status, GateStatus.NOT_RUN)
        self.assertEqual(by_id["F"].status, GateStatus.NOT_RUN)
        self.assertEqual(by_id["J"].status, GateStatus.NOT_RUN)
        self.assertEqual(by_id["H"].status, GateStatus.PASSED)
        self.assertFalse(rollup["release_ready"])

        # Gate I on empty directory must not pass
        with tempfile.TemporaryDirectory() as empty_dir:
            gates_empty = run_release_gates(src_root=pathlib.Path(empty_dir))
            by_id_empty = {g.gate_id: g for g in gates_empty}
            self.assertNotEqual(by_id_empty["I"].status, GateStatus.PASSED)

        # Gate F with underpowered calibration (n_reps=60) honestly returns INCONCLUSIVE
        with tempfile.TemporaryDirectory() as tmp:
            cal_small = pathlib.Path(tmp) / "cal_small.json"
            run_null_calibration(n_reps=60, seed=42, out_path=cal_small)
            gates_small = run_release_gates(
                src_root=REPO_ROOT / "src" / "enter_mr",
                calibration_artifact=cal_small,
            )
            by_id_small = {g.gate_id: g for g in gates_small}
            self.assertEqual(by_id_small["F"].status, GateStatus.INCONCLUSIVE)

            # Gate F with full calibration (n_reps=250) passes
            cal_full = pathlib.Path(tmp) / "cal_full.json"
            run_null_calibration(n_reps=250, seed=42, out_path=cal_full)
            gates_cal = run_release_gates(
                src_root=REPO_ROOT / "src" / "enter_mr",
                calibration_artifact=cal_full,
            )
            by_id_cal = {g.gate_id: g for g in gates_cal}
            self.assertEqual(by_id_cal["F"].status, GateStatus.PASSED)

    def test_mr417_mr461_ast_and_prose_claim_linter(self) -> None:
        self.assertGreaterEqual(len(RULE_ENFORCEMENT_LAYERS), 10)
        with tempfile.TemporaryDirectory() as tmp:
            bad_py = pathlib.Path(tmp) / "bad_sample.py"
            bad_py.write_text(
                "def f(val, d):\n    assert val is not None\n    x = 0.0 if val.is_missing else val.value\n    return x + d.get('overlap_fraction', 0.0)\n",
                encoding="utf-8",
            )
            violations = lint_ast_path(bad_py)
            rule_ids = {v.rule_id for v in violations}
            self.assertIn("ENT340", rule_ids)
            self.assertIn("ENT301", rule_ids)

            bad_md = pathlib.Path(tmp) / "bad.md"
            bad_md.write_text(
                "Our MR-IVW result confirms no horizontal pleiotropy and colocalization proves causality.\n",
                encoding="utf-8",
            )
            prose_hits = lint_markdown_claims(bad_md)
            self.assertGreaterEqual(len(prose_hits), 1)

            good_md = pathlib.Path(tmp) / "good.md"
            good_md.write_text(
                "Under the stated instrumental-variable assumptions, the IVW estimate is "
                "compatible with a positive association; horizontal pleiotropy cannot be ruled out.\n",
                encoding="utf-8",
            )
            self.assertEqual(lint_markdown_claims(good_md), [])


if __name__ == "__main__":
    unittest.main()
