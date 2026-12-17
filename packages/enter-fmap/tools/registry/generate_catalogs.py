"""Deterministic generator and checker for ENTER-FMAP machine-readable JSON catalogs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import enter_fmap
from enter_fmap.registry.loader import load_registry
from enter_fmap.version import BAR_INCREMENT, ENGINE_NAME, ENTER_SIS_TARGET, SCHEMA_VERSION, __version__


def build_catalogs() -> dict[str, dict]:
    return {
        "repository.json": {
            "name": "enter-fmap",
            "namespace": "enter_fmap",
            "engine": ENGINE_NAME,
            "version": __version__,
            "schema_version": SCHEMA_VERSION,
            "enter_sis_target": ENTER_SIS_TARGET,
            "bar_increment": BAR_INCREMENT,
        },
        "public-api.json": {
            "namespace": "enter_fmap",
            "exports": sorted(enter_fmap.__all__),
            "experimental_reexported": False,
        },
        "cli.json": {
            "executable": "enter-fmap",
            "commands": [
                "doctor", "version", "capabilities",
                "registry list", "registry inspect", "registry verify",
                "validate", "inspect", "verify", "report", "verify-gates",
            ],
        },
        "capabilities.json": load_registry("capabilities", ROOT),
        "invariants.json": load_registry("invariants", ROOT),
        "methods.json": load_registry("methods", ROOT),
        "manuscript-lineage.json": load_registry("manuscripts", ROOT),
        "proof-obligations.json": load_registry("proof_obligations", ROOT),
        "limitations.json": load_registry("limitations", ROOT),
        "glossary.json": {
            "terms": {
                "BAR_INCREMENT": "Standing governance lock fixed at 0.",
                "MISS != 0.0": "Missingness is typed and never coerced to numerical zero.",
                "Observation fibre": "Equivalence class of parameters sharing an identical observation law.",
                "Experimental quarantine": "Experimental research programs are non-promotable by default.",
            }
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    out_dir = ROOT / "docs" / "catalog"
    out_dir.mkdir(parents=True, exist_ok=True)
    catalogs = build_catalogs()
    drift = []
    for fname, payload in catalogs.items():
        text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
        path = out_dir / fname
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                drift.append(fname)
        else:
            path.write_text(text, encoding="utf-8")
    if args.check:
        if drift:
            print(f"CATALOG DRIFT: {drift}", file=sys.stderr)
            return 40
        print(f"CATALOGS OK ({len(catalogs)} files)")
    else:
        print(f"Generated {len(catalogs)} deterministic catalogs in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
