"""DOC-012 / DOC-013 / DOC-022: Validate machine-readable catalogs and context packs."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT = ROOT / "docs" / "catalog"

REQUIRED = [
    "repository.json", "packages.json", "modules.json", "public-api.json",
    "cli.json", "capabilities.json", "contracts.json", "invariants.json",
    "glossary.json", "documentation.json", "limitations.json", "context-packs.json",
]


def test_all_catalogs_exist_and_parse() -> None:
    for name in REQUIRED:
        p = CAT / name
        assert p.exists(), f"Missing catalog {name}"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert "schema_version" in data or "catalog_schema_version" in data


def test_context_packs_resolve() -> None:
    packs = json.loads((CAT / "context-packs.json").read_text(encoding="utf-8"))["packs"]
    assert len(packs) == 12
    for pid, pack in packs.items():
        for rel in pack["files"]:
            assert (ROOT / rel).exists(), f"Pack {pid} missing {rel}"


def test_retrieval_index_jsonl_parses() -> None:
    lines = (CAT / "retrieval-index.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) >= 50
    for line in lines:
        rec = json.loads(line)
        assert rec["id"] and (ROOT / rec["path"]).exists()
