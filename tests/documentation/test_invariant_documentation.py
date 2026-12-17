"""DOC-014 / DOC-015 / DOC-016 / DOC-018: Verify all 12 invariants and limitations are documented."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_twelve_invariants_documented() -> None:
    invs = json.loads((ROOT / "docs/catalog/invariants.json").read_text(encoding="utf-8"))["invariants"]
    assert len(invs) == 12
    ids = [i["id"] for i in invs]
    assert ids == [f"INV-{n:03d}" for n in range(1, 13)]
    inv_md = (ROOT / "docs/governance/scientific-invariants.md").read_text(encoding="utf-8")
    for inv_id in ids:
        assert inv_id in inv_md


def test_limitations_and_synthetic_labeling() -> None:
    lims = json.loads((ROOT / "docs/catalog/limitations.json").read_text(encoding="utf-8"))["limitations"]
    assert len(lims) >= 6
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "synthetic_validation" in readme
    assert "ADR-005" in readme
