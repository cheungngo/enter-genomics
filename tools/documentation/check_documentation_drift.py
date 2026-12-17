"""Check that package versions, CLI commands, and invariants match authoritative code and metadata."""

from __future__ import annotations

import json
from _common import REPO_ROOT, ensure_workspace_sys_path, load_toml


def main() -> int:
    ensure_workspace_sys_path()
    from enter_genomics.cli.main import build_parser

    compat = load_toml(REPO_ROOT / "compatibility.toml")
    pkgs_json = json.loads((REPO_ROOT / "docs" / "catalog" / "packages.json").read_text(encoding="utf-8"))
    errors: list[str] = []

    for pkg in pkgs_json["packages"]:
        expected = compat["components"][pkg["distribution_name"]]["imported_version"]
        if pkg["version"] != expected:
            errors.append(f"Version drift for {pkg['distribution_name']}: catalog={pkg['version']} vs compatibility.toml={expected}")

    parser = build_parser()
    live_cmds: set[str] = set()
    for a in parser._actions:
        if hasattr(a, "choices") and isinstance(a.choices, dict):
            live_cmds.update(a.choices.keys())
    cli_json = json.loads((REPO_ROOT / "docs" / "catalog" / "cli.json").read_text(encoding="utf-8"))
    doc_cmds = {c["name"] for c in cli_json["commands"]}
    if live_cmds != doc_cmds:
        errors.append(f"CLI drift: live={sorted(live_cmds)} vs catalog={sorted(doc_cmds)}")

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for pkg in pkgs_json["packages"]:
        if pkg["namespace"] not in readme or pkg["version"] not in readme:
            errors.append(f"README missing namespace or version for {pkg['distribution_name']}")

    if errors:
        for e in errors:
            print("DRIFT:", e)
        return 1
    print("check_documentation_drift: OK (zero drift across versions, CLI commands, and README).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
