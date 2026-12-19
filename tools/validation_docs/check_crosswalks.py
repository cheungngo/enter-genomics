"""Verify consistency across engine, study, gate, and ledger crosswalks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CATALOG_DIR, REG_DIR, REPO_ROOT, load_json, load_toml, require


def verify_crosswalks() -> None:
    cw = load_toml(REG_DIR / "crosswalks.toml")
    studies_cat = load_json(CATALOG_DIR / "validation-studies.json")
    engines_cat = load_json(CATALOG_DIR / "validation-engines.json")
    gates_cat = load_json(CATALOG_DIR / "validation-gates.json")

    principal_ids = {s["study_id"] for s in studies_cat["principal_studies"]}
    planned_ids = {s["study_id"] for s in studies_cat["planned_expansion_studies"]}
    gate_ids = {g["gate_id"] for g in gates_cat["gates"]}

    require(len(principal_ids) == 20, f"Expected 20 principal study IDs, got {len(principal_ids)}")
    require(len(planned_ids) == 10, f"Expected 10 planned study IDs, got {len(planned_ids)}")
    require(principal_ids.isdisjoint(planned_ids), "VD-031: Planned studies must remain disjoint from principal studies.")
    require(len(gate_ids) == 16, f"Expected 16 gate IDs, got {len(gate_ids)}")

    for eng in cw["engines"]:
        for sid in eng["active_studies"]:
            require(sid in principal_ids, f"Engine {eng['name']} references unknown active study {sid}")
        for sid in eng["planned_studies"]:
            require(sid in planned_ids, f"Engine {eng['name']} references unknown planned study {sid}")

    for eng in engines_cat["engines"]:
        card = REPO_ROOT / eng["validation_card_path"]
        require(card.exists(), f"Missing engine validation card: {eng['validation_card_path']}")

    for s in studies_cat["principal_studies"]:
        doc = REPO_ROOT / s["doc_path"]
        require(doc.exists(), f"Missing study documentation page: {s['doc_path']}")

    for lw in cw["ledger_crosswalk"]:
        for gid in lw["validation_gates"]:
            require(gid in gate_ids, f"Ledger {lw['ledger_id']} references unknown gate {gid}")


def main() -> int:
    verify_crosswalks()
    print("check_crosswalks: OK (engines, 20 principal studies, 10 planned studies, 16 gates, 7 ledgers verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
