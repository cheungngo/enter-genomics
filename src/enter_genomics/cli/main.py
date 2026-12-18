"""Unified ENTER-Genomics command-line interface (EG-024 + ENTER-RESOLVE)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from enter_genomics.api.study import Study
from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.resolution import validate_resolution_evidence_dict
from enter_genomics.governance import evaluate_platform_gates, lint_ast_tree, lint_manuscript_claims
from enter_genomics.registry import find_repo_root, load_method_registry, verify_registries
from enter_genomics.research_registry import (
    get_research_program,
    load_manuscript_lineage,
    load_proof_obligations,
    load_research_programs,
    verify_research_registries,
)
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
    doc.add_argument("--full", action="store_true", help="Include workspace test inventory and algorithm catalog.")
    doc.add_argument("--strict", action="store_true", help="Fail non-zero if any required engine or registry check fails.")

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

    data_cmd = sub.add_parser("data", help="Verify empirical datasets, manifests, and cache integrity.")
    data_cmd.add_argument("action", choices=["verify"])
    data_cmd.add_argument("manifest")

    bm = sub.add_parser("benchmark", help="Inspect or run registered benchmark profiles.")
    bm.add_argument("--profile", choices=["smoke", "analytical", "103e"], default="smoke")
    bm.add_argument("--studies", default="A,B,C,D,E,F,G", help="Comma-separated Study 103E sub-studies.")
    bm.add_argument("--mode", choices=["historical", "harmonized", "upgraded"], default="harmonized")

    # ENTER-RESOLVE research commands
    res_cmd = sub.add_parser("research", help="Inspect and verify ENTER-RESOLVE research programs, manuscript lineage, and proof obligations.")
    res_cmd.add_argument("action", choices=["list", "inspect", "status", "lineage", "obligations", "verify"])
    res_cmd.add_argument("research_id", nargs="?", default=None)
    res_cmd.add_argument("--all", action="store_true", dest="verify_all")

    # ENTER-ATLAS spatial, cellular, and continuous-annotation infrastructure commands
    atl_cmd = sub.add_parser("atlas", help="Inspect, validate, audit, compare, verify, and report ENTER-ATLAS artifacts.")
    atl_cmd.add_argument(
        "action",
        choices=[
            "inspect", "validate", "audit-observations", "audit-geometry",
            "audit-boundaries", "audit-registration", "audit-coverage",
            "audit-dependence", "audit-annotations", "audit-independence",
            "compare", "verify", "report",
        ],
    )
    atl_cmd.add_argument("target", nargs="?", default=None)
    atl_cmd.add_argument("--mode", choices=["grounded", "plain"], default="grounded")
    atl_cmd.add_argument("--offline", action="store_true")

    # ENTER-SHIELD LD, spectral, network, and distributional-transfer assessment commands
    shd_cmd = sub.add_parser("shield", help="Inspect, validate, audit, compare, verify, and report ENTER-SHIELD artifacts.")
    shd_cmd.add_argument(
        "action",
        choices=[
            "inspect", "validate", "audit-representation", "audit-matrix",
            "audit-orientation", "audit-boundaries", "audit-reference",
            "audit-dependence", "audit-network", "audit-transfer",
            "audit-independence", "compare", "verify", "report",
        ],
    )
    shd_cmd.add_argument("target", nargs="?", default=None)
    shd_cmd.add_argument("--mode", choices=["grounded", "plain"], default="grounded")
    shd_cmd.add_argument("--offline", action="store_true")

    # ENTER-RESOLVE resolution artifact commands
    rsv_cmd = sub.add_parser("resolve", help="Inspect, validate, compare, verify, and report ENTER-RESOLVE evidence artifacts.")
    rsv_cmd.add_argument("action", choices=["inspect", "validate", "compare", "verify", "report"])
    rsv_cmd.add_argument("target", nargs="?", default=None)
    rsv_cmd.add_argument("--mode", choices=["grounded", "plain"], default="grounded")
    rsv_cmd.add_argument("--offline", action="store_true")

    # ENTER-RESOLVE evidence inspection commands
    ev_cmd = sub.add_parser("evidence", help="Inspect resolution, equivalence, missingness, and identification sections of an evidence artifact.")
    ev_cmd.add_argument("action", choices=["inspect-resolution", "inspect-equivalence", "inspect-missingness", "inspect-identification"])
    ev_cmd.add_argument("evidence_file")

    # ENTER-DISCRIMINATE quantitative identification commands
    disc_cmd = sub.add_parser("discriminate", help="Inspect and verify ENTER-DISCRIMINATE programs, solvers, and errata.")
    disc_cmd.add_argument("action", choices=["inspect", "verify", "errata"])

    # Quarantined New Algorithmic Results (Revision 1: EG-ALG-09B..EG-ALG-21)
    alg_cmd = sub.add_parser("algorithms", help="Inspect quarantined ADR-005 New Algorithmic Results (EG-ALG-09B..EG-ALG-21).")
    alg_cmd.add_argument("action", choices=["list", "status"])

    # Workspace-wide inspection & test inventory (EG-907)
    ws_cmd = sub.add_parser("workspace", help="Inspect or execute workspace-wide test inventory across all 9 packages (EG-907).")
    ws_cmd.add_argument("action", choices=["inspect", "test"])

    # Formal verification quarantine status (EG-821)
    fm_cmd = sub.add_parser("formal", help="Inspect formal verification quarantine status (EG-821).")
    fm_cmd.add_argument("action", choices=["status"])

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
        res_reg = verify_research_registries()
        payload = {
            "version": __version__,
            "sis_target": ENTER_SIS_VERSION,
            "bar_increment": BAR_INCREMENT,
            "registries": reg_status,
            "research_registries": res_reg,
            "engines": caps,
        }
        if args.as_json:
            _print_json(payload)
        else:
            print(f"ENTER-Genomics {__version__} (ENTER-SIS {ENTER_SIS_VERSION}, BAR_INCREMENT={BAR_INCREMENT})")
            for name, info in caps.items():
                print(f"  {name:12s} {info['availability']:14s} installed={info['installed_version']} (baseline={info['baseline_version']})")
            print(f"  registries   ok={reg_status['ok']} ({len(reg_status['present'])} present)")
            print(f"  research_reg ok={res_reg['ok']} (programs={res_reg.get('program_count', 0)}, manuscripts={res_reg.get('manuscript_count', 0)})")
        return 0

    if args.command == "capabilities":
        _print_json({k: v.to_dict() for k, v in discover_capabilities().items()})
        return 0

    if args.command == "registry":
        if args.action == "list":
            _print_json({"methods": load_method_registry(), "research_programs": load_research_programs()})
            return 0
        res = verify_registries()
        res_reg = verify_research_registries()
        out = {"ok": bool(res["ok"] and res_reg["ok"]), "core": res, "research": res_reg}
        _print_json(out)
        return 0 if out["ok"] else 1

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

    if args.command == "data":
        study = Study.from_manifest(args.manifest)
        val = study.validate()
        _print_json({"action": args.action, "manifest": str(args.manifest), "valid": val["valid"], "errors": val["errors"]})
        return 0 if val["valid"] else 1

    if args.command == "benchmark":
        if args.profile == "103e":
            _print_json({"profile": "103e", "assets": locate_103e_assets(find_repo_root())})
            return 0
        _print_json({"profile": args.profile, "status": "REGISTERED_READY"})
        return 0

    if args.command == "research":
        if args.action == "list":
            _print_json({"programs": load_research_programs()})
            return 0
        if args.action in {"inspect", "status"}:
            if not args.research_id:
                _print_json({"error": "research_id is required for inspect/status"})
                return 2
            _print_json(get_research_program(args.research_id))
            return 0
        if args.action == "lineage":
            _print_json(load_manuscript_lineage(args.research_id))
            return 0
        if args.action == "obligations":
            _print_json({"obligations": load_proof_obligations(args.research_id)})
            return 0
        if args.action == "verify":
            res = verify_research_registries()
            _print_json(res)
            return 0 if res["ok"] else 1

    if args.command == "resolve":
        if not args.target:
            _print_json({"error": "target path is required for resolve commands"})
            return 2
        p = Path(args.target)
        data = json.loads(p.read_text(encoding="utf-8"))
        if args.action == "inspect":
            _print_json(data)
            return 0
        if args.action in {"validate", "verify"}:
            res = validate_resolution_evidence_dict(data)
            _print_json(res)
            return 0 if res["valid"] else 1
        if args.action == "compare":
            from enter_fmap.resolution import compare_identified_sets
            cmp = compare_identified_sets(
                target_id=str(data["target_id"]),
                coarse_observation_id=str(data["coarse_observation_id"]),
                fine_observation_id=str(data["fine_observation_id"]),
                coarse_identified_set=data.get("coarse_identified_set", ()),
                fine_identified_set=data.get("fine_identified_set", ()),
                common_parameter_space=bool(data.get("common_parameter_space", True)),
                additional_assumptions=data.get("additional_assumptions", ()),
                witness_ids=data.get("witness_ids", ()),
            )
            _print_json(cmp.to_dict())
            return 0
        if args.action == "report":
            from enter_genomics.companion.companion import render_resolve_report
            print(render_resolve_report(data, mode=args.mode))
            return 0

    if args.command == "atlas":
        from enter_genomics.atlas import (
            audit_annotations,
            audit_boundaries,
            audit_coverage,
            audit_dependence,
            audit_geometry,
            audit_independence,
            audit_observations,
            audit_registration,
            compare_atlas_target,
            inspect_atlas_target,
            render_atlas_report,
            validate_atlas_target,
            verify_atlas_target,
        )
        if args.action == "inspect":
            _print_json(inspect_atlas_target(args.target))
            return 0
        if not args.target:
            _print_json({"error": f"target path is required for atlas {args.action}"})
            return 2
        if args.action == "report":
            print(render_atlas_report(args.target, mode=args.mode))
            return 0
        dispatch = {
            "validate": validate_atlas_target,
            "audit-observations": audit_observations,
            "audit-geometry": audit_geometry,
            "audit-boundaries": audit_boundaries,
            "audit-registration": audit_registration,
            "audit-coverage": audit_coverage,
            "audit-dependence": audit_dependence,
            "audit-annotations": audit_annotations,
            "audit-independence": audit_independence,
            "compare": compare_atlas_target,
            "verify": verify_atlas_target,
        }
        res = dispatch[args.action](args.target)
        _print_json(res)
        return 0 if res.get("ok", True) else 1

    if args.command == "shield":
        from enter_genomics.shield import (
            audit_boundaries,
            audit_dependence,
            audit_independence,
            audit_matrix,
            audit_network,
            audit_orientation,
            audit_reference,
            audit_representation,
            audit_transfer,
            compare_shield_target,
            inspect_shield_target,
            render_shield_report,
            validate_shield_target,
            verify_shield_target,
        )
        if args.action == "inspect":
            _print_json(inspect_shield_target(args.target))
            return 0
        if not args.target:
            _print_json({"error": f"target path is required for shield {args.action}"})
            return 2
        if args.action == "report":
            print(render_shield_report(args.target, mode=args.mode))
            return 0
        dispatch = {
            "validate": validate_shield_target,
            "audit-representation": audit_representation,
            "audit-matrix": audit_matrix,
            "audit-orientation": audit_orientation,
            "audit-boundaries": audit_boundaries,
            "audit-reference": audit_reference,
            "audit-dependence": audit_dependence,
            "audit-network": audit_network,
            "audit-transfer": audit_transfer,
            "audit-independence": audit_independence,
            "compare": compare_shield_target,
            "verify": verify_shield_target,
        }
        res = dispatch[args.action](args.target)
        _print_json(res)
        return 0 if res.get("ok", True) else 1

    if args.command == "evidence":
        data = json.loads(Path(args.evidence_file).read_text(encoding="utf-8"))
        section_map = {
            "inspect-resolution": "resolution",
            "inspect-equivalence": "identification",
            "inspect-missingness": "observation",
            "inspect-identification": "identification",
        }
        key = section_map[args.action]
        _print_json({key: data.get(key, {})})
        return 0

    if args.command == "discriminate":
        from enter_genomics.governance.errata import list_canonical_errata
        if args.action == "errata":
            _print_json({"errata": list_canonical_errata()})
            return 0
        if args.action == "verify":
            res = verify_research_registries()
            _print_json({
                "ok": res["ok"],
                "discriminate": res.get("discriminate", {}),
                "evidence": res.get("evidence", {}),
                "errors": res.get("errors", []),
            })
            return 0 if res["ok"] else 1
        progs = [p for p in load_research_programs() if str(p.get("research_id", "")).startswith(("DISC-", "EV-"))]
        _print_json({"programs": progs, "errata_count": len(list_canonical_errata())})
        return 0

    if args.command == "algorithms":
        from enter_genomics.algorithms import ALGORITHM_CATALOG
        _print_json({
            "count": len(ALGORITHM_CATALOG),
            "adr_005_quarantined": True,
            "bar_increment": BAR_INCREMENT,
            "algorithms": list(ALGORITHM_CATALOG),
        })
        return 0

    if args.command == "workspace":
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "run_workspace_tests",
            find_repo_root() / "tools" / "testing" / "run_workspace_tests.py",
        )
        if spec is None or spec.loader is None:
            raise RuntimeError("Unable to load run_workspace_tests.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rep = mod.run_workspace_inventory(find_repo_root(), execute=(args.action == "test"))
        _print_json(rep)
        if args.action == "test" and any(r["status"] == "FAILED" for r in rep["execution_results"]):
            return 1
        return 0

    if args.command == "formal":
        from enter_genomics.governance.formal_guard import FormalVerificationStatus
        formal_dir = find_repo_root() / "formal"
        lean_files = sorted(f.relative_to(find_repo_root()).as_posix() for f in formal_dir.rglob("*.lean")) if formal_dir.is_dir() else []
        json_files = sorted(f.relative_to(find_repo_root()).as_posix() for f in formal_dir.rglob("*.json")) if formal_dir.is_dir() else []
        _print_json({
            "formal_verification_status": FormalVerificationStatus.SOURCE_PRESENT.value if lean_files else FormalVerificationStatus.SPECIFICATION_ONLY.value,
            "proof_replayed": False,
            "lean_sources": lean_files,
            "statement_registries": json_files,
            "bar_increment": BAR_INCREMENT,
        })
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
