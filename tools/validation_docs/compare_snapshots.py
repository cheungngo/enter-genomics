"""Compare two ENTER-VALIDATE snapshots and emit structured historical differences."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import load_json


def compare_snapshot_dicts(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    old_gates = {g["gate_id"]: g.get("current_verified_status") for g in old.get("gates", [])}
    new_gates = {g["gate_id"]: g.get("current_verified_status") for g in new.get("gates", [])}
    gate_diffs = {
        gid: {"before": old_gates.get(gid), "after": new_gates.get(gid)}
        for gid in sorted(set(old_gates) | set(new_gates))
        if old_gates.get(gid) != new_gates.get(gid)
    }
    return {
        "old_snapshot_id": old.get("snapshot_id"),
        "new_snapshot_id": new.get("snapshot_id"),
        "validator_commit_changed": old.get("validator", {}).get("commit") != new.get("validator", {}).get("commit"),
        "target_commit_changed": old.get("target", {}).get("commit") != new.get("target", {}).get("commit"),
        "protocol_digest_changed": old.get("protocol", {}).get("digest") != new.get("protocol", {}).get("digest"),
        "gate_status_changes": gate_diffs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two snapshot JSON files.")
    parser.add_argument("old_snapshot", type=Path)
    parser.add_argument("new_snapshot", type=Path)
    args = parser.parse_args()
    diff = compare_snapshot_dicts(load_json(args.old_snapshot), load_json(args.new_snapshot))
    print(json.dumps(diff, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
