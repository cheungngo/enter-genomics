"""DOC-006 / DOC-007: Verify CLI catalog and docs/reference/cli.md match build_parser()."""
from __future__ import annotations
import json
from pathlib import Path
from enter_genomics.cli.main import build_parser

ROOT = Path(__file__).resolve().parents[2]


def test_cli_catalog_matches_live_parser() -> None:
    parser = build_parser()
    live_cmds: set[str] = set()
    for a in parser._actions:
        if hasattr(a, "choices") and isinstance(a.choices, dict):
            live_cmds.update(a.choices.keys())
    cli_json = json.loads((ROOT / "docs/catalog/cli.json").read_text(encoding="utf-8"))
    doc_cmds = {c["name"] for c in cli_json["commands"]}
    assert live_cmds == doc_cmds
    cli_md = (ROOT / "docs/reference/cli.md").read_text(encoding="utf-8")
    for cmd in live_cmds:
        assert f"enter-genomics {cmd}" in cli_md
