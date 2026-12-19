"""Import a pinned external ENTER-VALIDATE snapshot export with strict provenance guards."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REG_DIR, load_json, load_toml, require, write_json_deterministic
from verify_snapshot import verify_snapshot_dict


def import_snapshot_file(export_path: Path, lock_path: Path | None = None) -> dict:
    sources = load_toml(REG_DIR / "sources.toml")
    candidate = load_json(export_path)
    target_lock = lock_path or (REG_DIR / "snapshots.lock.json")

    if target_lock.exists():
        existing = load_json(target_lock)
        require(
            "historical_pilot_0_1_0" in candidate,
            "VD-032: Imported snapshot must preserve historical_pilot_0_1_0.",
        )
        old_neg_ids = {n["id"] for n in existing.get("negative_and_unresolved_findings", [])}
        new_neg_ids = {n["id"] for n in candidate.get("negative_and_unresolved_findings", [])}
        missing_neg = old_neg_ids - new_neg_ids
        require(
            not missing_neg,
            f"VD-033 / VALDOC-INV-011: Imported snapshot drops prior negative findings: {sorted(missing_neg)}",
        )

    verify_snapshot_dict(candidate, sources)
    write_json_deterministic(target_lock, candidate)
    return candidate


def main() -> int:
    parser = argparse.ArgumentParser(description="Import and verify an ENTER-VALIDATE snapshot JSON.")
    parser.add_argument("export_json", type=Path, help="Path to pinned ENTER-VALIDATE export JSON.")
    args = parser.parse_args()
    imported = import_snapshot_file(args.export_json)
    print(f"import_snapshot: OK ({imported['snapshot_id']}, status={imported['snapshot_status']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
