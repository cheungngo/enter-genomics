"""Offline-first ENTER-FMAP CLI supporting doctor, capabilities, registry, validate, inspect, verify, report, and verify-gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from enter_fmap.adapters.enter_core import probe_enter_core
from enter_fmap.adapters.enter_genomics import probe_enter_genomics
from enter_fmap.certification.verification import verify_bundle
from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.exceptions import EnterFmapError, InvalidInputError
from enter_fmap.governance.invariants import verify_all_gates
from enter_fmap.registry.loader import (
    REQUIRED_REGISTRIES,
    find_package_root,
    inspect_registry_entry,
    load_registry,
    verify_registries,
)
from enter_fmap.reporting.json_report import render_json_report
from enter_fmap.reporting.markdown import render_markdown_report
from enter_fmap.version import BAR_INCREMENT, ENGINE_NAME, ENTER_SIS_TARGET, __version__


def _load_bundle_file(path_str: str) -> EvidenceBundle:
    path = Path(path_str)
    if not path.is_file():
        raise InvalidInputError(f"Bundle file not found: {path_str}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InvalidInputError(f"Invalid JSON in {path_str}: {exc}") from exc
    return EvidenceBundle.from_dict(raw)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="enter-fmap", description="ENTER-FMAP scientific infrastructure CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check installation, registries, adapters, and invariants.")
    p_doc.add_argument("--format", choices=("text", "json"), default="text")

    sub.add_parser("version", help="Print package version and standing invariants.")

    p_cap = sub.add_parser("capabilities", help="Display implemented and experimental capabilities.")
    p_cap.add_argument("--format", choices=("text", "json"), default="text")

    p_reg = sub.add_parser("registry", help="List, inspect, or verify TOML registries.")
    reg_sub = p_reg.add_subparsers(dest="registry_cmd", required=True)
    reg_sub.add_parser("list", help="List available registries.")
    p_reg_insp = reg_sub.add_parser("inspect", help="Inspect a registry entry by ID.")
    p_reg_insp.add_argument("entry_id")
    reg_sub.add_parser("verify", help="Verify all required TOML registries.")

    p_val = sub.add_parser("validate", help="Validate an evidence bundle JSON file against contracts.")
    p_val.add_argument("bundle")

    p_insp = sub.add_parser("inspect", help="Inspect an evidence bundle JSON file.")
    p_insp.add_argument("bundle")
    p_insp.add_argument("--format", choices=("text", "json"), default="json")

    p_ver = sub.add_parser("verify", help="Run verification gates on an evidence bundle JSON file.")
    p_ver.add_argument("bundle")
    p_ver.add_argument("--format", choices=("text", "json"), default="json")

    p_rep = sub.add_parser("report", help="Generate a deterministic offline report for an evidence bundle.")
    p_rep.add_argument("bundle")
    p_rep.add_argument("--mode", choices=("grounded",), default="grounded")
    p_rep.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_rep.add_argument("--offline", action="store_true", default=True)

    p_gates = sub.add_parser("verify-gates", help="Execute ENTER-FMAP scientific invariant gates.")
    p_gates.add_argument("--all", action="store_true", default=True)
    p_gates.add_argument("--format", choices=("text", "json"), default="text")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "version":
            print(f"{ENGINE_NAME} {__version__} (ENTER-SIS {ENTER_SIS_TARGET} target, BAR_INCREMENT={BAR_INCREMENT})")
            return 0

        if args.command == "doctor":
            reg = verify_registries()
            gates = verify_all_gates()
            payload = {
                "engine": ENGINE_NAME,
                "version": __version__,
                "enter_sis_target": ENTER_SIS_TARGET,
                "bar_increment": BAR_INCREMENT,
                "registries": reg,
                "gates_passed": gates.passed,
                "adapters": {
                    "enter_core": probe_enter_core(),
                    "enter_genomics": probe_enter_genomics(),
                },
            }
            if args.format == "json":
                print(json.dumps(payload, indent=2, sort_keys=True))
            else:
                print(f"{ENGINE_NAME} {__version__} (ENTER-SIS {ENTER_SIS_TARGET} target, BAR_INCREMENT={BAR_INCREMENT})")
                print(f"  registries      ok={reg['ok']} ({len(reg['present'])} present)")
                print(f"  gates           passed={gates.passed} ({len(gates.checks)} checks)")
                print(f"  enter-core      available={payload['adapters']['enter_core']['available']}")
                print(f"  enter-genomics  available={payload['adapters']['enter_genomics']['available']}")
            return 0 if (reg["ok"] and gates.passed) else 20

        if args.command == "capabilities":
            data = load_registry("capabilities")
            if args.format == "json":
                print(json.dumps(data, indent=2, sort_keys=True))
            else:
                for cap in data.get("capabilities", []):
                    print(f"{cap['id']:16s} {cap['status']:24s} {cap['summary']}")
            return 0

        if args.command == "registry":
            if args.registry_cmd == "list":
                for fname in REQUIRED_REGISTRIES:
                    print(fname)
                return 0
            if args.registry_cmd == "inspect":
                found = inspect_registry_entry(args.entry_id)
                if found is None:
                    print(f"Entry not found: {args.entry_id}", file=sys.stderr)
                    return 10
                print(json.dumps(found, indent=2, sort_keys=True))
                return 0
            if args.registry_cmd == "verify":
                res = verify_registries()
                print(json.dumps(res, indent=2, sort_keys=True))
                return 0 if res["ok"] else 20

        if args.command == "validate":
            bundle = _load_bundle_file(args.bundle)
            print(f"VALID: {bundle.result_id} ({bundle.engine} {bundle.engine_version})")
            return 0

        if args.command == "inspect":
            bundle = _load_bundle_file(args.bundle)
            if args.format == "json":
                print(json.dumps(bundle.to_dict(), indent=2, sort_keys=True))
            else:
                print(f"result_id={bundle.result_id} method={bundle.method.id} identification={bundle.identification.status.value}")
            return 0

        if args.command == "verify":
            bundle = _load_bundle_file(args.bundle)
            rep = verify_bundle(bundle)
            if args.format == "json":
                print(json.dumps(rep.to_dict(), indent=2, sort_keys=True))
            else:
                print(f"target={rep.target_id} passed={rep.passed} checks={len(rep.checks)}")
            return 0 if rep.passed else 20

        if args.command == "report":
            bundle = _load_bundle_file(args.bundle)
            rep = verify_bundle(bundle)
            if args.format == "json":
                print(render_json_report(bundle, rep))
            else:
                print(render_markdown_report(bundle, rep), end="")
            return 0 if rep.passed else 20

        if args.command == "verify-gates":
            rep = verify_all_gates(find_package_root())
            if args.format == "json":
                print(json.dumps(rep.to_dict(), indent=2, sort_keys=True))
            else:
                for chk in rep.checks:
                    print(f"{chk.gate_id:10s} {'PASS' if chk.passed else 'FAIL':4s}  {chk.detail}")
            return 0 if rep.passed else 22

        return 2
    except EnterFmapError as exc:
        print(f"ERROR [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
