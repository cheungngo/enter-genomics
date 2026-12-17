"""DOC-008 / DOC-009 / DOC-021: Verify public API catalog resolves against live imports."""
from __future__ import annotations
import importlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_public_api_symbols_exist_in_namespaces() -> None:
    data = json.loads((ROOT / "docs/catalog/public-api.json").read_text(encoding="utf-8"))
    assert data["symbol_count"] >= 800
    loaded = {}
    for rec in data["symbols"]:
        ns = rec["namespace"]
        if ns not in loaded:
            loaded[ns] = importlib.import_module(ns)
        assert hasattr(loaded[ns], rec["symbol"]), f"Missing symbol {rec['qualified_name']}"
