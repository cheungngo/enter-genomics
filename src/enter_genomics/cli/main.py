"""Unified ENTER-Genomics command-line interface (EG-024)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from enter_genomics.api.study import Study
from enter_genomics.capabilities import discover_capabilities
from enter_genomics.governance import evaluate_platform_gates, lint_ast_tree, lint_manuscript_claims
from enter_genomics.registry import find_repo_root, load_method_registry, verify_registries
from enter_genomics.validation import locate_103e_assets
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__
from enter_genomics.workflow.engine import replay_bundle, verify_bundle


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="enter-genomics", description="Unified ENTER-Genomics scientific computing and evidence-governance CLI.")
    sub = p.add_subparsers(dest="command")

    sub.add_parser("version", help="Print platform and ENTER-SIS versions.")

    doc = sub.add_parser("doctor", help="Inspect installed engines and registry integrity.")
    doc.add_argument("--json", action="store_true", dest="as_json")

    sub.add_parser("capabilities", help="Show discovered engine capabilities.")

    reg = sub.add_parser("registry", help="Inspect or verify centralized registries.")
    reg.add_argument("action", choices=["list", "verify"])

    val = sub.add_parser("validate", help="Validate a registered study manifest.")
    val.add_argument("manifest")

    pln = sub.add_parser("plan", help="Compile a frozen execution plan from a study manifest.")
    pln.add_argument("manifest")

    run = sub.add_parser("run", help="Run a registered study manifest and emit a reproducibility bundle.")
    run.add_argument("manifest")
    run.add_argument("--out", required=True)

    vl = sub.add_parser("verify-ledger", help="Verify study bundle checksums and execution witnesses.")
    vl.add_argument("bundle_dir")

    vg = sub.add_parser("verify-gates", help="Evaluate Platform Gates A-P.")
    vg.add_argument("--all", action="store_true")
    vg.add_argument("--strict", action="store_true")
    vg.add_argument("--profile", default="integrated")

    la = sub.add_parser("lint-ast", help="Run platform AST invariant linter.")
    la.add_argument("target", nargs="?", default="src")

    lc = sub.add_parser("lint-claims", help="Lint a manuscript markdown file for prohibited claims.")
    lc.add_argument("manuscript")

    rep = sub.add_parser("report", help="Regenerate offline Scientific Companion HTML.")
    rep.add_argument("bundle_dir")
    rep.add_argument("--mode", choices=["grounded", "develop", "plain"], default="grounded")
    rep.add_argument("--offline", action="store_true")

    rpl = sub.add_parser("replay", help="Numerically replay a frozen study bundle.")
    rpl.add_argument("bundle_dir")
    rpl.add_argument("--out", required=True)

    bm = sub.add_parser("benchmark", help="Inspect or run registered benchmark profiles.")
    bm.add_argument("--profile", choices=["smoke", "analytical", "103e"], default="smoke")

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0

    if args.command == "version":
        _print_json({"enter_genomics": __version__, "enter_sis_target": ENTER_SIS_VERSION, "bar_increment": BAR_INCREMENT})
        return 0

    if args.command == "doctor":
        caps = {k: v.to_dict() for k, v in discover_capabilities().items()}
        reg_status = verify_registries()
        payload = {"version": __version__, "sis_target": ENTER_SIS_VERSION, "bar_increment": BAR_INCREMENT, "registries": reg_status, "engines": caps}
        if args.as_json:
            _print_json(payload)
        else:
            print(f"ENTER-Genomics {__version__} (ENTER-SIS {ENTER_SIS_VERSION}, BAR_INCREMENT={BAR_INCREMENT})")
            for name, info in caps.items():
                print(f"  {name:12s} {info['availability']:14s} installed={info['installed_version']} (baseline={info['baseline_version']})")
            print(f"  registries   ok={reg_status['ok']} ({len(reg_status['present'])} present)")
        return 0

    if args.command == "capabilities":
        _print_json({k: v.to_dict() for k, v in discover_capabilities().items()})
        return 0

    if args.command == "registry":
        if args.action == "list":
            _print_json({"methods": load_method_registry()})
            return 0
        res = verify_registries()
        _print_json(res)
        return 0 if res["ok"] else 1

    if args.command == "validate":
        res = Study.load(args.manifest).validate()
        _print_json(res)
        return 0 if res["valid"] else 1

    if args.command == "plan":
        plan = Study.load(args.manifest).plan()
        _print_json(plan.to_dict())
        return 0

    if args.command == "run":
        result = Study.load(args.manifest).run(args.out)
        _print_json({"output_dir": str(result.output_dir), "plan_digest": result.plan_digest, "verified": result.verify()["ok"]})
        return 0

    if args.command == "verify-ledger":
        res = verify_bundle(args.bundle_dir)
        _print_json(res)
        return 0 if res["ok"] else 1

    if args.command == "verify-gates":
        res = evaluate_platform_gates(profile=args.profile)
        _print_json(res)
        if args.strict and not res["release_ready"]:
            return 1
        return 0

    if args.command == "lint-ast":
        res = lint_ast_tree(Path(args.target))
        _print_json(res)
        return 0 if res["ok"] else 1

    if args.command == "lint-claims":
        text = Path(args.manuscript).read_text(encoding="utf-8")
        res = lint_manuscript_claims(text)
        _print_json(res)
        return 0 if res["ok"] else 1

    if args.command == "report":
        bdir = Path(args.bundle_dir)
        bundle_data = {
            "plan": json.loads((bdir / "execution_plan.json").read_text(encoding="utf-8")),
            "ledgers": {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (bdir / "ledgers").glob("*.json")},
            "evidence": {
                "graph": json.loads((bdir / "evidence" / "graph.json").read_text(encoding="utf-8")),
                "contradictions": json.loads((bdir / "evidence" / "contradictions.json").read_text(encoding="utf-8")),
                "open_obligations": json.loads((bdir / "evidence" / "open_obligations.json").read_text(encoding="utf-8")),
            },
        }
        from enter_genomics.companion import render_companion_html
        out_html = bdir / "reporting" / f"companion_{args.mode}.html"
        out_html.write_text(render_companion_html(bundle_data, mode=args.mode), encoding="utf-8")
        _print_json({"written": str(out_html), "mode": args.mode})
        return 0

    if args.command == "replay":
        res = replay_bundle(args.bundle_dir, args.out)
        _print_json(res)
        return 0 if res["ok"] else 1

    if args.command == "benchmark":
        if args.profile == "103e":
            _print_json({"profile": "103e", "assets": locate_103e_assets(find_repo_root())})
            return 0
        _print_json({"profile": args.profile, "status": "REGISTERED_READY"})
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
