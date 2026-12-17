"""CLI, TOML registry, abstract example, and offline reporting tests."""

from __future__ import annotations

import json
from pathlib import Path

from enter_fmap.cli.main import main
from enter_fmap.registry.loader import find_package_root, load_registry, verify_registries


def test_registries_complete_with_25_invariants_and_29_manuscripts() -> None:
    root = find_package_root()
    ver = verify_registries(root)
    assert ver["ok"] is True
    inv = load_registry("invariants", root)["invariants"]
    assert len(inv) == 25
    ms = load_registry("manuscripts", root)["manuscripts"]
    assert len(ms) == 29
    assert all(m["bar_increment"] == 0 for m in ms)
    assert all(m["target_theorem_proved"] is False for m in ms)


def test_cli_commands_and_examples(capsys) -> None:
    root = find_package_root()
    assert main(["version"]) == 0
    capsys.readouterr()
    assert main(["doctor", "--format", "json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert doc["bar_increment"] == 0
    assert doc["gates_passed"] is True

    assert main(["capabilities", "--format", "json"]) == 0
    capsys.readouterr()
    assert main(["registry", "verify"]) == 0
    capsys.readouterr()
    assert main(["registry", "inspect", "Big06-B"]) == 0
    insp = json.loads(capsys.readouterr().out)
    assert insp["entry"]["id"] == "Big06-B"
    assert main(["verify-gates", "--all"]) == 0
    capsys.readouterr()

    for ex in ("ambiguity/bundle.json", "missingness/bundle.json", "numerical-validity/bundle.json"):
        p = str(root / "examples" / ex)
        assert main(["validate", p]) == 0
        capsys.readouterr()
        assert main(["verify", p, "--format", "json"]) == 0
        vout = json.loads(capsys.readouterr().out)
        assert vout["passed"] is True
        assert main(["report", p, "--mode", "grounded", "--offline"]) == 0
        md = capsys.readouterr().out
        assert "Five Independently Evaluated Dimensions" in md
