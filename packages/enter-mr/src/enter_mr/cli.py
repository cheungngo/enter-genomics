"""Section 25 & Section 27: enter-mr command-line interface (v1.0.0)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from enter_mr._compat import EXTRA_STATUS_REGISTRY, inspect_sibling_ecosystem
from enter_mr.audit.gates import GateRollup, rollup_release_gates, run_release_gates
from enter_mr.audit.linter import lint_ast_path, lint_markdown_claims, lint_result_bundle
from enter_mr.calibration.synthetic import SCENARIO_REGISTRY, generate_synthetic_scenario, run_null_calibration
from enter_mr.contracts.manifest import StudyManifest
from enter_mr.contracts.missingness import BAR_INCREMENT
from enter_mr.registry.methods import get_validation_record, list_method_specs
from enter_mr.reporting.bundle import load_bundle_provenance, verify_study_bundle
from enter_mr.study import MRStudy
from enter_mr.workflow.compare import compare_study_bundles
from enter_mr.workflow.planner import compile_execution_plan
from enter_mr.workflow.replay import replay_study_bundle


def _cmd_version(_args: argparse.Namespace) -> int:
    print(json.dumps({"package": "enter-mr", "version": "1.0.0", "bar_increment": BAR_INCREMENT}, indent=2))
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    info = {
        "package": "enter-mr",
        "version": "1.0.0",
        "bar_increment": BAR_INCREMENT,
        "miss_ne_zero": True,
        "python": sys.version.split()[0],
        "extras": EXTRA_STATUS_REGISTRY,
        "siblings": inspect_sibling_ecosystem(probe=bool(getattr(args, "probe", False))),
    }
    print(json.dumps(info, indent=2, sort_keys=True))
    return 0


def _cmd_capabilities(args: argparse.Namespace) -> int:
    methods = list_method_specs()
    payload = {
        "methods": methods,
        "validation_records": [get_validation_record(m["method_id"]).to_dict() for m in methods],
        "siblings": inspect_sibling_ecosystem(probe=True),
        "extras": EXTRA_STATUS_REGISTRY,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        for m in methods:
            print(f"{m['method_id']:18s} {m['implementation_kind']:24s} {m['primary_role']}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    manifest = StudyManifest.from_file(args.manifest)
    plan = compile_execution_plan(manifest)
    print(
        json.dumps(
            {
                "valid": True,
                "study_id": manifest.study_id,
                "mode": manifest.mode,
                "manifest_sha256": plan.manifest_sha256,
                "estimand": manifest.estimand.to_dict(),
            },
            indent=2,
        )
    )
    return 0


def _cmd_plan(args: argparse.Namespace) -> int:
    manifest = StudyManifest.from_file(args.manifest)
    plan = compile_execution_plan(manifest)
    print(json.dumps(plan.to_dict(), indent=2, sort_keys=True))
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    study = MRStudy.from_manifest(args.manifest)
    study.validate_inputs()
    study.select_instruments()
    study.harmonize()
    study.audit_identification()
    study.estimate()
    study.run_sensitivity()
    out = study.export_bundle(args.out)
    print(
        json.dumps(
            {
                "status": "COMPLETED",
                "study_id": study.manifest.study_id,
                "study_mode": study.plan.study_mode,
                "bundle_dir": str(out),
            },
            indent=2,
        )
    )
    return 0


def _cmd_verify_ledger(args: argparse.Namespace) -> int:
    ok, errors = verify_study_bundle(args.bundle)
    print(json.dumps({"verified": ok, "errors": errors}, indent=2))
    return 0 if ok else 1


def _cmd_inspect(args: argparse.Namespace) -> int:
    ok, errors = verify_study_bundle(args.bundle)
    if not ok:
        print(json.dumps({"verified": False, "errors": errors}, indent=2))
        return 1
    prov = load_bundle_provenance(args.bundle)
    print(json.dumps({"verified": True, "provenance": prov}, indent=2))
    return 0


def _cmd_replay(args: argparse.Namespace) -> int:
    mode = getattr(args, "mode", "numerical")
    rep = replay_study_bundle(args.bundle, mode=mode)
    print(json.dumps(rep.to_dict(), indent=2))
    return 0 if rep.replayed or rep.status.value == "PROVENANCE_LOADED" else 1


def _cmd_compare(args: argparse.Namespace) -> int:
    rep = compare_study_bundles(args.baseline, args.candidate)
    print(json.dumps(rep.to_dict(), indent=2))
    return 0


def _cmd_obligations(args: argparse.Namespace) -> int:
    p = Path(args.bundle) / "unresolved_obligations.json"
    print(p.read_text(encoding="utf-8") if p.exists() else "[]")
    return 0 if p.exists() else 1


def _cmd_closure(args: argparse.Namespace) -> int:
    p = Path(args.bundle) / "closure_ledger.json"
    print(p.read_text(encoding="utf-8") if p.exists() else "{}")
    return 0 if p.exists() else 1


def _cmd_lint_ast(args: argparse.Namespace) -> int:
    viols = lint_ast_path(args.target)
    print(json.dumps({"target": args.target, "n_violations": len(viols), "violations": [v.to_dict() for v in viols]}, indent=2))
    return 0 if len(viols) == 0 else 1


def _cmd_lint_claims(args: argparse.Namespace) -> int:
    target = Path(args.target)
    if target.is_file() and target.suffix.lower() in (".md", ".txt", ".tex"):
        viols = lint_markdown_claims(target, evidence_dir=getattr(args, "evidence", None))
    else:
        viols = lint_result_bundle(target)
    print(json.dumps({"bundle": str(target), "n_violations": len(viols), "violations": [v.to_dict() for v in viols]}, indent=2))
    return 0 if len(viols) == 0 else 1


def _cmd_verify_gates(args: argparse.Namespace) -> int:
    src_root = Path(__file__).resolve().parent
    gates = run_release_gates(
        src_root=src_root,
        profile=args.profile,
        reference_artifact=args.reference_artifact,
        calibration_artifact=args.calibration_artifact,
        bundle_dir=args.bundle,
    )
    summary = rollup_release_gates(gates, profile=args.profile)
    print(json.dumps(summary, indent=2))
    if summary["status"] in (GateRollup.FAILED.value.upper(), GateRollup.INVALID_EVIDENCE.value.upper()):
        return 1
    if args.strict and not summary["release_ready"]:
        return 1
    return 0


def _cmd_calibrate(args: argparse.Namespace) -> int:
    res = run_null_calibration(
        n_reps=args.reps,
        seed=args.seed,
        scenario_id=args.scenario,
        out_path=args.out,
    )
    print(json.dumps(res, indent=2))
    return 0


def _cmd_simulate(args: argparse.Namespace) -> int:
    syn = generate_synthetic_scenario(args.scenario, n_snps=args.n_snps, seed=args.seed)
    print(
        json.dumps(
            {
                "scenario_id": syn.scenario_id,
                "true_theta": syn.true_theta,
                "n_exposure_records": len(syn.exposure_table.records),
                "n_outcome_records": len(syn.outcome_table.records),
                "has_ld_matrix": syn.ld_matrix is not None,
                "metadata": syn.metadata,
            },
            indent=2,
        )
    )
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    if args.profile == "negative-controls":
        from enter_mr.classical.wald import wald_ratio
        from enter_mr.contracts.estimand import EstimandContract, EstimandKind

        est = EstimandContract("X", "Y", EstimandKind.LINEAR_TOTAL_EFFECT, "SD", "SD", "syn", "life")
        w0 = wald_ratio(0.0, 0.05, 0.2, 0.05, est)
        checks = {
            "zero_exposure_missing": w0.effect.is_missing and (w0.effect != 0.0),
            "unknown_scenario_rejected": "SIM-999" not in SCENARIO_REGISTRY,
            "bar_increment_zero": BAR_INCREMENT == 0,
        }
        ok = all(checks.values())
        print(json.dumps({"profile": "negative-controls", "passed": ok, "checks": checks}, indent=2))
        return 0 if ok else 1
    res = run_null_calibration(n_reps=50, seed=2026)
    print(json.dumps({"profile": args.profile, "summary": res}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="enter-mr", description="ENTER-MR identification-aware Mendelian randomization CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ver_cmd = sub.add_parser("version", help="Show enter-mr package version")
    p_ver_cmd.set_defaults(func=_cmd_version)

    p_doc = sub.add_parser("doctor", help="Inspect environment and sibling ecosystem")
    p_doc.add_argument("--json", action="store_true")
    p_doc.add_argument("--probe", action="store_true")
    p_doc.set_defaults(func=_cmd_doctor)

    p_cap = sub.add_parser("capabilities", help="List registered methods and validation records")
    p_cap.add_argument("--json", action="store_true")
    p_cap.set_defaults(func=_cmd_capabilities)

    p_val = sub.add_parser("validate", help="Validate a study manifest")
    p_val.add_argument("manifest")
    p_val.set_defaults(func=_cmd_validate)

    p_plan = sub.add_parser("plan", help="Compile and print authoritative ExecutionPlan")
    p_plan.add_argument("manifest")
    p_plan.set_defaults(func=_cmd_plan)

    p_run = sub.add_parser("run", help="Run a full identification-first MR study and emit bundle")
    p_run.add_argument("manifest")
    p_run.add_argument("--out", default="results")
    p_run.set_defaults(func=_cmd_run)

    p_ver = sub.add_parser("verify-ledger", help="Verify study bundle J1/J2/J3 completeness and SHA-256 checksums")
    p_ver.add_argument("bundle")
    p_ver.set_defaults(func=_cmd_verify_ledger)

    p_ins = sub.add_parser("inspect", help="Inspect frozen provenance of a verified bundle")
    p_ins.add_argument("bundle")
    p_ins.set_defaults(func=_cmd_inspect)

    p_rep = sub.add_parser("replay", help="Recompute a frozen study bundle and verify numerical reproduction")
    p_rep.add_argument("bundle")
    p_rep.add_argument("--mode", choices=["numerical", "full", "provenance"], default="numerical")
    p_rep.set_defaults(func=_cmd_replay)

    p_cmp = sub.add_parser("compare", help="Structured scientific comparison of two study bundles")
    p_cmp.add_argument("baseline")
    p_cmp.add_argument("candidate")
    p_cmp.set_defaults(func=_cmd_compare)

    p_ob = sub.add_parser("obligations", help="Display open causal obligations from a study bundle")
    p_ob.add_argument("bundle")
    p_ob.set_defaults(func=_cmd_obligations)

    p_cl = sub.add_parser("closure", help="Display Identification Closure Ledger from a study bundle")
    p_cl.add_argument("bundle")
    p_cl.set_defaults(func=_cmd_closure)

    p_la = sub.add_parser("lint-ast", help="Run ENT301-ENT340 AST checks on Python source")
    p_la.add_argument("target")
    p_la.set_defaults(func=_cmd_lint_ast)

    p_lc = sub.add_parser("lint-claims", help="Run ENT301-ENT340 scientific claim checks on a study bundle or Markdown file")
    p_lc.add_argument("target")
    p_lc.add_argument("--evidence", default=None)
    p_lc.set_defaults(func=_cmd_lint_claims)

    p_vg = sub.add_parser("verify-gates", help="Execute artifact-backed release verification gates A-J")
    p_vg.add_argument("--all", action="store_true")
    p_vg.add_argument("--strict", action="store_true")
    p_vg.add_argument("--profile", default="standalone")
    p_vg.add_argument("--reference-artifact", default=None)
    p_vg.add_argument("--calibration-artifact", default=None)
    p_vg.add_argument("--bundle", default=None)
    p_vg.set_defaults(func=_cmd_verify_gates)

    p_cal = sub.add_parser("calibrate", help="Run Monte Carlo calibration benchmark and write artifact")
    p_cal.add_argument("--profile", default="classical-null")
    p_cal.add_argument("--scenario", default="SIM-001")
    p_cal.add_argument("--reps", type=int, default=200)
    p_cal.add_argument("--seed", type=int, default=2026)
    p_cal.add_argument("--out", default=None)
    p_cal.set_defaults(func=_cmd_calibrate)

    p_sim = sub.add_parser("simulate", help="Generate a registered synthetic scenario (SIM-001..SIM-048)")
    p_sim.add_argument("--scenario", default="SIM-001")
    p_sim.add_argument("--n-snps", type=int, default=30)
    p_sim.add_argument("--seed", type=int, default=2026)
    p_sim.set_defaults(func=_cmd_simulate)

    p_bm = sub.add_parser("benchmark", help="Run negative-control or analytical benchmarks")
    p_bm.add_argument("--profile", default="negative-controls")
    p_bm.set_defaults(func=_cmd_benchmark)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
