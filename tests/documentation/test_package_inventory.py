"""DOC-003 / DOC-004 / DOC-005: Validate 8 reconciled engines (7 legacy + enter-fmap), namespaces, and version parity."""
from __future__ import annotations
import json, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_eight_packages_match_compatibility_toml() -> None:
    with (ROOT / "compatibility.toml").open("rb") as fh:
        compat = tomllib.load(fh)
    pkgs = json.loads((ROOT / "docs/catalog/packages.json").read_text(encoding="utf-8"))["packages"]
    assert len(pkgs) == len(compat["components"]) == 8
    for pkg in pkgs:
        dist = pkg["distribution_name"]
        comp = compat["components"][dist]
        assert pkg["version"] == comp["imported_version"]
        assert pkg["namespace"] == comp["namespace"]
        assert (ROOT / pkg["path"] / "README.md").exists()
        readme = (ROOT / pkg["path"] / "README.md").read_text(encoding="utf-8")
        assert f"component_id: {pkg['id']}" in readme
