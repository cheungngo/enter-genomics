"""End-to-end MRStudy, 24-file bundle verification, ENT301-ENT340 linter, Gates A-J, calibration, and CLI tests."""

import tempfile
import unittest
from pathlib import Path

from enter_mr.audit import GateStatus, lint_ast_path, lint_result_bundle, run_release_gates
from enter_mr.calibration import run_null_calibration
from enter_mr.cli import main as cli_main
from enter_mr.reporting import REQUIRED_BUNDLE_FILES, verify_study_bundle
from enter_mr.study import MRStudy


class TestEndToEndCLIAndGates(unittest.TestCase):
    def setUp(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        self.manifest = self.repo_root / "examples" / "synthetic_study.yaml"

    def test_full_study_bundle_checksums_and_claim_lint(self) -> None:
        study = MRStudy.from_manifest(self.manifest)
        study.validate_inputs()
        study.select_instruments()
        study.harmonize()
        study.audit_identification()
        study.estimate(["ivw", "egger", "weighted_median", "weighted_mode"])
        study.run_sensitivity()

        with tempfile.TemporaryDirectory() as td:
            bdir = study.export_bundle(td)
            for fname in REQUIRED_BUNDLE_FILES:
                self.assertTrue((bdir / fname).exists(), f"Missing {fname}")
            ok, errors = verify_study_bundle(bdir)
            self.assertTrue(ok, f"Bundle verification errors: {errors}")
            viols = lint_result_bundle(bdir)
            self.assertEqual(len(viols), 0, f"Unexpected claim violations: {viols}")

    def test_ast_linter_and_release_gates(self) -> None:
        src_dir = self.repo_root / "src" / "enter_mr"
        self.assertEqual(len(lint_ast_path(src_dir)), 0)
        gates = run_release_gates(src_root=src_dir)
        self.assertEqual(len(gates), 10)
        failed = [g for g in gates if g.status == GateStatus.FAILED]
        self.assertEqual(len(failed), 0, f"Failed gates: {failed}")

    def test_null_calibration_and_cli_commands(self) -> None:
        cal = run_null_calibration(n_reps=100, seed=2026)
        self.assertLess(cal["empirical_type_I_error"], 0.15)
        self.assertGreater(cal["confidence_set_coverage"], 0.85)

        self.assertEqual(cli_main(["doctor"]), 0)
        self.assertEqual(cli_main(["capabilities", "--json"]), 0)
        self.assertEqual(cli_main(["validate", str(self.manifest)]), 0)
        self.assertEqual(cli_main(["verify-gates", "--all"]), 0)
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(cli_main(["run", str(self.manifest), "--out", td]), 0)
            self.assertEqual(cli_main(["verify-ledger", td]), 0)
            self.assertEqual(cli_main(["replay", td]), 0)
            self.assertEqual(cli_main(["lint-claims", td]), 0)


if __name__ == "__main__":
    unittest.main()
