"""Unified ENTER-Genomics command-line interface with strict exit codes and derived reporting (BUG-009..012)."""

from __future__ import annotations

import argparse
import json
import platform
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

from enter_genomics.api.study import Study
from enter_genomics.capabilities import discover_capabilities
from enter_genomics.errors import (
    EXIT_FAILURE,
    EXIT_GATE_FAILURE,
    EXIT_INVALID_MANIFEST,
    EXIT_MISSING_CAPABILITY,
    EXIT_OK,
    EXIT_VERIFICATION_FAILURE,
    EnterGenomicsError,
)
from enter_genomics.governance import evaluate_platform_gates, lint_ast_tree, lint_manuscript_claims
from enter_genomics.governance.gates import collect_gate_evidence
from enter_genomics.registry import find_repo_root, load_method_registry, verify_registries
from enter_genomics.validation import locate_103e_assets
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__
from enter_genomics.workflow.engine import generate_derived_report, replay_bundle, verify_bundle


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="enter-genomics", description="Unified ENTER-Genomics scientific computing and evidence-governance CLI.")
    sub = p.add_subparsers(dest="command")

    sub.add_parser("version", help="Print platform and ENTER-SIS versions.")

    doc = sub.add_parser("doctor", help="Inspect installed engines and registry integrity.")
    doc.add_argument("--json", action="store_true", dest="as_json")
    doc.add_argument("--strict", action="store_true", help="Fail with exit code 4 if any engine is unavailable.")

    sub.add_parser("capabilities", help="Show discovered engine capabilities.")

    reg = sub.add_parser("registry", help="Inspect or verify centralized registries.")
    reg.add_argument("action", choices=["list", "verify"])

    val = sub.add_parser("validate", help="Validate a registered study manifest.")
    val.add_argument("manifest")

    pln = sub.add_parser("plan", help="Compile a frozen execution plan from a study manifest.")
    pln.add_argument("manifest")

    run = sub.add_parser("run", help="Run a registered study manifest and emit an immutable reproducibility bundle.")
    run.add_argument("manifest")
    run.add_argument("--out", required=True)

    vl = sub.add_parser("verify-ledger", help="Verify study bundle checksums, schemas, and execution witnesses (V1-V10).")
    vl.add_argument("bundle_dir")

    vg = sub.add_parser("verify-gates", help="Evaluate Platform Gates A-P from real checks and evidence artifacts.")
    vg.add_argument("--all", action="store_true", help="Evaluate all 16 gates A-P.")
    vg.add_argument("--strict", action="store_true", help="Exit with code 9 when release_ready is False.")
    vg.add_argument("--profile", default="integrated")
    vg.add_argument("--evidence", default=None, help="Path to JSON file containing executed gate evidence artifacts.")
    vg.add_argument("--bundle", default=None, help="Path to verified study bundle supplying Gate N and Gate O evidence.")

    la = sub.add_parser("lint-ast", help="Run platform AST invariant linter.")
    la.add_argument("target", nargs="?", default="src")

    lc = sub.add_parser("lint-claims", help="Lint a manuscript markdown file for prohibited claims.")
    lc.add_argument("manuscript")

    rep = sub.add_parser("report", help="Regenerate offline Scientific Companion HTML into a derived directory (preserving source bundle checksums).")
    rep.add_argument("bundle_dir")
    rep.add_argument("--mode", choices=["grounded", "develop", "plain"], default="grounded")
    rep.add_argument("--offline", action="store_true")
    rep.add_argument("--out", default=None, help="Optional explicit output HTML path (must be outside immutable bundle to preserve checksums).")

    rpl = sub.add_parser("replay", help="Numerically replay a frozen study bundle with strict plan-digest verification.")
    rpl.add_argument("bundle_dir")
    rpl.add_argument("--out", required=True)

    bm = sub.add_parser("benchmark", help="List, inspect, run, or verify registered benchmark profiles.")
    bm.add_argument("action", nargs="?", choices=["list", "inspect", "run", "verify"], default="inspect")
    bm.add_argument("--profile", choices=["smoke", "analytical", "103e"], default="smoke")

    return p


def _handle_benchmark(action: str, profile: str) -> int:
    root = find_repo_root()
    profiles = {
        "smoke": {
            "profile": "smoke",
            "manifest": str(root / "studies" / "synthetic_end_to_end" / "study.json"),
            "kind": "synthetic_validation",
            "status": "REGISTERED",
        },
        "analytical": {
            "profile": "analytical",
            "manifest": str(root / "studies" / "synthetic_end_to_end" / "study.json"),
            "kind": "synthetic_validation",
            "status": "REGISTERED",
        },
        "103e": {
            "profile": "103e",
            "kind": "empirical_asset_check",
            "status": "NOT_RUN",
        },
    }

    if action == "list":
        _print_json({"profiles": list(profiles.values())})
        return EXIT_OK

    if action == "inspect":
        if profile == "103e":
            assets = locate_103e_assets(root)
            any_found = any(assets.values()) if isinstance(assets, dict) else False
            _print_json({
                "profile": "103e",
                "status": "ASSETS_AVAILABLE" if any_found else "NOT_RUN",
                "executed": False,
                "assets": assets,
            })
            return EXIT_OK
        info = dict(profiles[profile])
        info["executed"] = False
        info["status"] = "NOT_RUN"
        _print_json(info)
        return EXIT_OK

    if action in {"run", "verify"}:
        if profile == "103e":
            _print_json({
                "profile": "103e",
                "status": "NOT_RUN",
                "executed": False,
                "reason": "Empirical benchmark execution is disabled pending independent engine review.",
            })
            return EXIT_MISSING_CAPABILITY
        manifest_path = Path(profiles[profile]["manifest"])
        if not manifest_path.is_file():
            _print_json({"profile": profile, "status": "FAILED", "executed": False, "reason": f"Manifest not found: {manifest_path}"})
            return EXIT_FAILURE
        tracemalloc.start()
        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="eg_bench_") as tmpdir:
            res = Study.load(manifest_path).run(Path(tmpdir) / "bundle")
            ver = res.verify()
        elapsed = time.perf_counter() - t0
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        ok = bool(ver["ok"])
        _print_json({
            "profile": profile,
            "status": "COMPLETED" if ok else "FAILED",
            "executed": True,
            "verified": ok,
            "runtime_seconds": round(elapsed, 6),
            "peak_memory_kib": round(peak_bytes / 1024.0, 2),
            "platform_version": __version__,
            "python": sys.version.split()[0],
            "os": platform.platform(),
        })
        return EXIT_OK if ok else EXIT_VERIFICATION_FAILURE

    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return EXIT_OK

    try:
        if args.command == "version":
            _print_json({"enter_genomics": __version__, "enter_sis_target": ENTER_SIS_VERSION, "bar_increment": BAR_INCREMENT})
            return EXIT_OK

        if args.command == "doctor":
            caps = {k: v.to_dict() for k, v in discover_capabilities().items()}
            reg_status = verify_registries()
            payload = {
                "version": __version__,
                "sis_target": ENTER_SIS_VERSION,
                "bar_increment": BAR_INCREMENT,
                "registries": reg_status,
                "engines": caps,
            }
            if args.as_json:
                _print_json(payload)
            else:
                print(f"ENTER-Genomics {__version__} (ENTER-SIS {ENTER_SIS_VERSION}, BAR_INCREMENT={BAR_INCREMENT})")
                for name, info in caps.items():
                    print(f"  {name:12s} {info['availability']:14s} installed={info['installed_version']} (baseline={info['baseline_version']})")
                print(f"  registries   ok={reg_status['ok']} ({len(reg_status['present'])} present)")
            if not reg_status["ok"]:
                return EXIT_VERIFICATION_FAILURE
            if args.strict and any(info["availability"] != "available" for info in caps.values()):
                return EXIT_MISSING_CAPABILITY
            return EXIT_OK

        if args.command == "capabilities":
            _print_json({k: v.to_dict() for k, v in discover_capabilities().items()})
            return EXIT_OK

        if args.command == "registry":
            if args.action == "list":
                _print_json({"methods": load_method_registry()})
                return EXIT_OK
            res = verify_registries()
            _print_json(res)
            return EXIT_OK if res["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "validate":
            res = Study.load(args.manifest).validate()
            _print_json(res)
            return EXIT_OK if res["valid"] else EXIT_INVALID_MANIFEST

        if args.command == "plan":
            plan = Study.load(args.manifest).plan()
            _print_json(plan.to_dict())
            return EXIT_OK

        if args.command == "run":
            result = Study.load(args.manifest).run(args.out)
            ver = result.verify()
            _print_json({
                "output_dir": str(result.output_dir),
                "plan_digest": result.plan_digest,
                "run_status": result.run_status,
                "verified": ver["ok"],
                "verification_status": ver["status"],
            })
            return EXIT_OK if ver["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "verify-ledger":
            res = verify_bundle(args.bundle_dir)
            _print_json(res)
            return EXIT_OK if res["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "verify-gates":
            ev = collect_gate_evidence(
                bundle_dir=args.bundle,
                evidence_file=args.evidence,
                run_ast_lint=bool(args.all),
            )
            res = evaluate_platform_gates(
                profile=args.profile,
                evidence_artifacts=ev,
                include_all=True if args.all else True,
            )
            _print_json(res)
            if args.strict and not res["release_ready"]:
                return EXIT_GATE_FAILURE
            return EXIT_OK

        if args.command == "lint-ast":
            res = lint_ast_tree(Path(args.target))
            _print_json(res)
            return EXIT_OK if res["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "lint-claims":
            text = Path(args.manuscript).read_text(encoding="utf-8")
            res = lint_manuscript_claims(text)
            _print_json(res)
            return EXIT_OK if res["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "report":
            bdir = Path(args.bundle_dir)
            src_ver = verify_bundle(bdir)
            if not src_ver["ok"]:
                _print_json({"ok": False, "error": "Source bundle failed verification; refusing to render report.", "verification": src_ver})
                return EXIT_VERIFICATION_FAILURE
            out_html = generate_derived_report(bdir, mode=args.mode, output_path=args.out)
            _print_json({"written": str(out_html), "mode": args.mode, "source_bundle": str(bdir), "source_verified": True})
            return EXIT_OK

        if args.command == "replay":
            res = replay_bundle(args.bundle_dir, args.out)
            _print_json(res)
            return EXIT_OK if res["ok"] else EXIT_VERIFICATION_FAILURE

        if args.command == "benchmark":
            return _handle_benchmark(args.action, args.profile)

        return EXIT_OK
    except EnterGenomicsError as exc:
        _print_json(exc.to_envelope())
        return exc.exit_code
    except FileNotFoundError as exc:
        _print_json({"error": {"code": "EG_IO_NOT_FOUND", "category": "io", "message": str(exc), "recoverable": False}})
        return EXIT_INVALID_MANIFEST


if __name__ == "__main__":
    raise SystemExit(main())
