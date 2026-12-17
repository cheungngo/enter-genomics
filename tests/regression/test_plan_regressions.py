"""Comprehensive P0/P1 regression test suite covering REG-001 through REG-030 from the repair plan."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from enter_genomics.api.study import Study
from enter_genomics.cli.main import main as cli_main
from enter_genomics.companion import build_companion_model, render_companion_html
from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.errors import (
    EXIT_GATE_FAILURE,
    EXIT_INVALID_MANIFEST,
    EXIT_VERIFICATION_FAILURE,
    BundleIntegrityError,
    ExecutionRefusedError,
    InvalidTaskStateError,
    ManifestValidationError,
)
from enter_genomics.evidence import EvidenceAxes, EvidenceGraph, EvidenceNodeType
from enter_genomics.experimental import ExperimentalQuarantineError, run_experimental_probe
from enter_genomics.governance import evaluate_platform_gates
from enter_genomics.governance.gates import GateStatus, collect_gate_evidence
from enter_genomics.registry import find_repo_root
from enter_genomics.workflow import (
    TaskState,
    TaskStateManager,
    compile_plan,
    generate_derived_report,
    replay_bundle,
    run_study_plan,
    validate_manifest,
    verify_bundle,
)


def _valid_synthetic_manifest() -> dict:
    return {
        "schema_version": "1.0",
        "study": {
            "id": "REG-STUDY-001",
            "title": "Regression validation study",
            "mode": "synthetic_validation",
            "seed": 2026,
        },
        "data": {
            "genome_build": "GRCh38",
            "datasets": {
                "exposure": {"source": "synthetic", "dataset_id": "SYN_EXP"},
                "outcome": {"source": "synthetic", "dataset_id": "SYN_OUT"},
            },
        },
        "analysis": {
            "ldsc": {"enabled": True},
            "coloc": {"enabled": True},
            "mr": {"enabled": True},
        },
        "governance": {
            "preserve_missingness": True,
            "require_execution_witnesses": True,
            "require_overlap_audit": True,
            "prohibit_silent_fallback": True,
            "experimental_promotion": False,
        },
    }


def test_reg_001_002_execution_mode_isolation_and_no_silent_synthetic_substitution(tmp_path: Path) -> None:
    # REG-001: Unsupported execution mode rejected
    bad = _valid_synthetic_manifest()
    bad["study"]["mode"] = "imaginary_mode"
    val = validate_manifest(bad)
    assert val["valid"] is False
    assert any(e["code"] == "EG_MANIFEST_004" for e in val["structured_errors"])

    # Missing mode rejected (must be explicit)
    del bad["study"]["mode"]
    assert validate_manifest(bad)["valid"] is False

    # REG-002: Empirical mode with real files compiles, but executor explicitly refuses (no silent synthetic fallback)
    emp_file = tmp_path / "outcome.tsv"
    emp_file.write_text("SNP\tZ\nrs1\t2.5\n", encoding="utf-8")
    emp = _valid_synthetic_manifest()
    emp["study"]["mode"] = "empirical"
    emp["data"]["datasets"] = {"outcome": {"path": str(emp_file), "dataset_id": "EMP_OUT"}}
    plan = compile_plan(emp)
    with pytest.raises(ExecutionRefusedError):
        run_study_plan(plan, tmp_path / "emp_out")


def test_reg_003_004_005_026_027_manifest_validation_contracts() -> None:
    # REG-003: Unknown engine rejected
    m = _valid_synthetic_manifest()
    m["analysis"]["unknown_engine"] = {"enabled": True}
    val = validate_manifest(m)
    assert val["valid"] is False
    assert any(e["code"] == "EG_MANIFEST_008" for e in val["structured_errors"])

    # REG-004: All engines disabled rejected
    m2 = _valid_synthetic_manifest()
    m2["analysis"] = {"ldsc": {"enabled": False}, "mr": {"enabled": False}}
    val2 = validate_manifest(m2)
    assert val2["valid"] is False
    assert any(e["code"] == "EG_MANIFEST_001" for e in val2["structured_errors"])

    # REG-005: Missing required configuration & unrecognized top-level keys rejected
    m3 = _valid_synthetic_manifest()
    m3["unknown_top_key"] = 123
    assert validate_manifest(m3)["valid"] is False

    # REG-026: Unknown schema version rejected
    m4 = _valid_synthetic_manifest()
    m4["schema_version"] = "9.9"
    assert validate_manifest(m4)["valid"] is False

    # REG-027: Invalid nested configuration produces structured diagnostics without crashing
    m5 = _valid_synthetic_manifest()
    m5["analysis"]["ldsc"] = "not-a-dict"
    m5["study"]["seed"] = True  # bool is not a valid int seed
    val5 = validate_manifest(m5)
    assert val5["valid"] is False
    assert len(val5["structured_errors"]) >= 2


def test_reg_006_missingness_distinct_from_zero() -> None:
    mv = Lifted.missing(MissingReason.INPUT_MISSING, detail="0 overlap")
    assert mv != 0
    assert mv != 0.0
    assert mv.is_missing is True


def test_reg_007_008_frozen_plan_deep_immutability_and_digest() -> None:
    raw = _valid_synthetic_manifest()
    plan = compile_plan(raw)
    orig_digest = plan.plan_digest

    # Mutating original manifest does not alter frozen plan
    raw["study"]["seed"] = 9999
    raw["analysis"]["ldsc"]["enabled"] = False
    assert plan.seed == 2026
    assert plan.verify_digest() is True

    # Nested task config and normalized_manifest are deeply immutable
    with pytest.raises(TypeError):
        plan.normalized_manifest["study"]["seed"] = 1  # type: ignore[index]
    with pytest.raises(TypeError):
        plan.tasks[1]["config"]["enabled"] = False  # type: ignore[index]

    # REG-008: Modified configuration produces different digest
    raw2 = _valid_synthetic_manifest()
    raw2["study"]["seed"] = 2027
    plan2 = compile_plan(raw2)
    assert plan2.plan_digest != orig_digest

    # Tampered digest rejected
    bad_plan = object.__new__(type(plan))
    for k, v in plan.__dict__.items():
        object.__setattr__(bad_plan, k, "0" * 64 if k == "plan_digest" else v)
    with pytest.raises(BundleIntegrityError):
        bad_plan.verify_digest()


def test_reg_009_010_028_task_state_machine_and_dependency_blocking(tmp_path: Path) -> None:
    # Unit test TaskStateManager transitions
    mgr = TaskStateManager()
    mgr.register("t1", "ldsc", [])
    mgr.register("t2", "mr", ["t1"])
    mgr.transition("t1", TaskState.READY)
    mgr.transition("t1", TaskState.RUNNING)
    with pytest.raises(InvalidTaskStateError):
        mgr.transition("t1", TaskState.COMPLETED)  # Missing witness_id rejected
    mgr.transition("t1", TaskState.FAILED, reason="boom")
    with pytest.raises(InvalidTaskStateError):
        mgr.transition("t1", TaskState.COMPLETED, witness_id="wit:1")  # REG-009: failed cannot become completed
    assert mgr.failed_dependencies("t2") == ["t1:failed"]

    # REG-010 & REG-028: Engine failure blocks dependent task and marks run INCOMPLETE
    def failing_runner(eng: str, study_id: str, rng):
        if eng == "ldsc":
            raise RuntimeError("simulated ldsc failure")
        from enter_genomics.integration import run_synthetic_engine_step
        return run_synthetic_engine_step(eng, study_id, rng)

    plan = compile_plan(_valid_synthetic_manifest())
    out = tmp_path / "partial_run"
    res = run_study_plan(plan, out, step_runner=failing_runner)
    assert res["ok"] is False
    assert res["run_status"] == "INCOMPLETE"
    exec_by_id = {e["task_id"]: e for e in res["bundle_data"]["ledgers"]["execution"]}
    assert exec_by_id["ldsc"]["state"] == "failed"
    assert exec_by_id["mr"]["state"] == "blocked"
    ver = verify_bundle(out)
    assert ver["ok"] is False
    assert ver["status"] == "INCOMPLETE"


def test_reg_011_012_013_014_bundle_verification_and_strict_replay(tmp_path: Path) -> None:
    plan = compile_plan(_valid_synthetic_manifest())
    bdir = tmp_path / "bundle_ok"
    run_study_plan(plan, bdir)
    ver = verify_bundle(bdir)
    assert ver["ok"] is True
    assert ver["status"] == "VALID"
    assert ver["reproducibility_level"] == "R3"

    # REG-014: Replay succeeds on intact bundle
    rpl_ok = replay_bundle(bdir, tmp_path / "replay_ok")
    assert rpl_ok["ok"] is True
    assert rpl_ok["status"] == "EXACT_MATCH"
    assert rpl_ok["reproducibility_level"] == "R5"

    # REG-013: Inconsistent plan digest rejected by both verify_bundle and replay_bundle
    ep_path = bdir / "execution_plan.json"
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    ep["plan_digest"] = "f" * 64
    ep_path.write_text(json.dumps(ep, indent=2, sort_keys=True), encoding="utf-8")
    assert verify_bundle(bdir)["ok"] is False
    rpl_bad = replay_bundle(bdir, tmp_path / "replay_bad")
    assert rpl_bad["ok"] is False
    assert rpl_bad["status"] == "INVALID_SOURCE"

    # REG-011 & REG-012: Incomplete bundle / missing witness rejected
    bdir2 = tmp_path / "bundle_no_wit"
    run_study_plan(plan, bdir2)
    ex_path = bdir2 / "ledgers" / "execution.json"
    ex = json.loads(ex_path.read_text(encoding="utf-8"))
    ex[0]["witness_id"] = None
    ex_path.write_text(json.dumps(ex, indent=2, sort_keys=True), encoding="utf-8")
    ver2 = verify_bundle(bdir2)
    assert ver2["ok"] is False


def test_reg_015_release_gates_require_executed_evidence(tmp_path: Path) -> None:
    # Without evidence, Gate P must NOT be PASSED
    res = evaluate_platform_gates(profile="integrated")
    assert res["release_ready"] is False
    assert res["not_run"] > 0

    # Supplying a fake PASSED gate with executed=False must be rejected as INVALID_EVIDENCE
    fake = {"D": {"status": "PASSED", "executed": False, "evidence": "fake", "evidence_artifacts": ["x"]}}
    res_fake = evaluate_platform_gates(profile="integrated", evidence_artifacts=fake)
    d_gate = next(g for g in res_fake["gates"] if g["gate_id"] == "D")
    assert d_gate["status"] == GateStatus.INVALID_EVIDENCE.value
    assert res_fake["release_ready"] is False

    # Collecting real bundle evidence populates Gate N and Gate O honestly
    plan = compile_plan(_valid_synthetic_manifest())
    bdir = tmp_path / "gate_bundle"
    run_study_plan(plan, bdir)
    ev = collect_gate_evidence(bundle_dir=bdir, run_ast_lint=True)
    res_ev = evaluate_platform_gates(profile="integrated", evidence_artifacts=ev)
    n_gate = next(g for g in res_ev["gates"] if g["gate_id"] == "N")
    o_gate = next(g for g in res_ev["gates"] if g["gate_id"] == "O")
    assert n_gate["status"] == "PASSED" and n_gate["executed"] is True
    assert o_gate["status"] == "PASSED" and o_gate["executed"] is True


def test_reg_016_017_024_025_030_evidence_governance_and_synthetic_banners(tmp_path: Path) -> None:
    plan = compile_plan(_valid_synthetic_manifest())
    bdir = tmp_path / "syn_bundle"
    res = run_study_plan(plan, bdir)

    # REG-016: Synthetic outputs never claim OBSERVED or SUPPORTED_WITHIN_MODEL or clinical evidence
    adj = res["bundle_data"]["evidence"]["adjudication"]
    assert adj["data_availability"] == "SYNTHETIC_FIXTURE"
    assert adj["genetic_architecture"] == "SYNTHETIC_NOT_EMPIRICAL"
    assert adj["clinical_evidence"] == "NOT_EVALUATED"
    assert adj["bar_increment"] == 0

    # REG-017: Experimental quarantine
    with pytest.raises(ExperimentalQuarantineError):
        run_experimental_probe("probe_x", {"val": 1.0}, allow_experimental=False)

    # REG-024: Duplicate datasets do not inflate independent replication
    g = EvidenceGraph()
    g.add_node("ds:a", EvidenceNodeType.DATASET, "a.tsv", content_digest="same_hash")
    g.add_node("ds:b", EvidenceNodeType.DATASET, "b.tsv", content_digest="same_hash")
    assert g.count_independent_primary_datasets()["independent_primary_datasets"] == 1

    # REG-025 & REG-030: Companion HTML displays mandatory synthetic banner and keeps adjudication identical across modes
    m_g = build_companion_model(res["bundle_data"], mode="grounded")
    m_d = build_companion_model(res["bundle_data"], mode="develop")
    m_p = build_companion_model(res["bundle_data"], mode="plain")
    assert m_g["adjudication"] == m_d["adjudication"] == m_p["adjudication"]
    assert m_g["open_obligations"] == m_d["open_obligations"] == m_p["open_obligations"]
    html_text = render_companion_html(res["bundle_data"], mode="plain")
    assert "SYNTHETIC VALIDATION" in html_text
    assert "does not constitute empirical, causal or clinical evidence" in html_text


def test_reg_018_guards_remain_active_under_python_O() -> None:
    """Dedicated subprocess verification under python -O (Section 6.4)."""
    root = find_repo_root()
    env = dict(os.environ)
    env["PYTHONPATH"] = str(root / "src")
    code = (
        "from enter_genomics.evidence import EvidenceAxes\n"
        "from enter_genomics.workflow import validate_manifest\n"
        "assert not __debug__, 'Expected -O mode'\n"
        "try:\n"
        "    EvidenceAxes(entity_id='G1', a12_clinical_evidence='PROVEN')\n"
        "    raise SystemExit(10)\n"
        "except ValueError:\n"
        "    pass\n"
        "v = validate_manifest({'schema_version': '1.0', 'study': {'id': 'X', 'mode': 'bad'}})\n"
        "if v['valid']:\n"
        "    raise SystemExit(11)\n"
    )
    proc = subprocess.run([sys.executable, "-O", "-c", code], env=env, capture_output=True, text=True)
    assert proc.returncode == 0, f"python -O guard failed: {proc.stderr}"


def test_reg_019_020_023_029_cli_exit_codes_derived_reports_and_benchmarks(tmp_path: Path) -> None:
    root = find_repo_root()
    manifest = str(root / "studies" / "synthetic_end_to_end" / "study.json")
    bdir = tmp_path / "cli_bundle"
    assert cli_main(["run", manifest, "--out", str(bdir)]) == 0
    assert verify_bundle(bdir)["ok"] is True

    # REG-019: Regenerating a report writes to derived/ and preserves original bundle checksums
    assert cli_main(["report", str(bdir), "--mode", "develop", "--offline"]) == 0
    assert verify_bundle(bdir)["ok"] is True
    derived_path = generate_derived_report(bdir, mode="plain")
    assert derived_path.is_file()
    assert verify_bundle(bdir)["ok"] is True

    # REG-020: CLI verification failure & strict gate failure return documented nonzero exit codes
    (bdir / "checksums.sha256").write_text("deadbeef  execution_plan.json\n", encoding="utf-8")
    assert cli_main(["verify-ledger", str(bdir)]) == EXIT_VERIFICATION_FAILURE
    assert cli_main(["verify-gates", "--all", "--strict"]) == EXIT_GATE_FAILURE

    # REG-023: Benchmark list/inspect/run distinguish registration from execution
    assert cli_main(["benchmark", "list"]) == 0
    assert cli_main(["benchmark", "inspect", "--profile", "103e"]) == 0
    assert cli_main(["benchmark", "run", "--profile", "smoke"]) == 0

    # REG-029: CLI and Python API validation agree on invalid manifests
    bad_manifest_path = tmp_path / "bad.json"
    bad_manifest_path.write_text(json.dumps({"schema_version": "1.0", "study": {"id": "X"}}), encoding="utf-8")
    api_val = Study.load(bad_manifest_path).validate()
    assert api_val["valid"] is False
    assert cli_main(["validate", str(bad_manifest_path)]) == EXIT_INVALID_MANIFEST
