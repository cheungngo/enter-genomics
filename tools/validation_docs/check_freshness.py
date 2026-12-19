"""Classify validation snapshot freshness against the current target repository revision."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REG_DIR, REPO_ROOT, load_json, load_toml


def classify_freshness(
    snapshot: dict[str, Any],
    *,
    current_target_version: str,
    current_target_commit: str | None = None,
    expected_protocol_digest: str | None = None,
) -> str:
    t = snapshot.get("target", {})
    if not t.get("commit") or not t.get("revision_verified"):
        return "TARGET_REVISION_UNVERIFIED"
    if expected_protocol_digest and snapshot.get("protocol", {}).get("digest") != expected_protocol_digest:
        return "STALE"
    if t.get("version") != current_target_version:
        return "STALE"
    if current_target_commit and t.get("commit") != current_target_commit:
        return "STALE"
    return "CURRENT"


def main() -> int:
    snap = load_json(REG_DIR / "snapshots.lock.json")
    pyproj = load_toml(REPO_ROOT / "pyproject.toml")
    sources = load_toml(REG_DIR / "sources.toml")
    state = classify_freshness(
        snap,
        current_target_version=pyproj["project"]["version"],
        expected_protocol_digest=sources["pinned_digests"]["protocols_toml"],
    )
    print(f"check_freshness: {state} (target_version={pyproj['project']['version']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
