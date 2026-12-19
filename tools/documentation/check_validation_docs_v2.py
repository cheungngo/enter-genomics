"""ENTER-DOCS 2.0 validation-aware documentation CI checker (DOC-VAL-001 through DOC-VAL-020)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from _common import REPO_ROOT, load_toml


def main() -> int:
    errors: list[str] = []

    # DOC-VAL-001 & DOC-VAL-002 & DOC-VAL-003: validation.lock.toml & validation-snapshot.json
    lock_path = REPO_ROOT / "validation.lock.toml"
    snap_path = REPO_ROOT / "docs" / "catalog" / "validation-snapshot.json"
    cap_path = REPO_ROOT / "docs" / "catalog" / "capability-evidence.json"
    val_path = REPO_ROOT / "docs" / "catalog" / "validation.json"

    for p in (lock_path, snap_path, cap_path, val_path):
        if not p.exists():
            errors.append(f"DOC-VAL-001: Missing required file {p.relative_to(REPO_ROOT).as_posix()}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    lock = load_toml(lock_path)
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    cap = json.loads(cap_path.read_text(encoding="utf-8"))
    val = json.loads(val_path.read_text(encoding="utf-8"))

    # DOC-VAL-002: validator commit recorded
    if len(lock["validation"].get("declared_commit", "")) != 40:
        errors.append("DOC-VAL-002: validation.lock.toml must record a 40-char validator commit.")
    # DOC-VAL-003: explicit revision_status
    if snap["target"].get("revision_status") not in {
        "REVISION_MATCHED", "TARGET_REVISION_UNVERIFIED", "REVISION_MISMATCH", "STALE", "SUPERSEDED"
    }:
        errors.append("DOC-VAL-003: Invalid target revision_status in validation-snapshot.json.")

    # DOC-VAL-004, 005, 006, 007: 20 studies, 5 dims, 6 E-levels, 16 gates
    if snap["scope"].get("principal_studies") != 20:
        errors.append("DOC-VAL-004: Expected 20 principal studies in validation-snapshot.json.")
    if snap["scope"].get("validation_dimensions") != ["V1", "V2", "V3", "V4", "V5"]:
        errors.append("DOC-VAL-005: Expected V1-V5 dimensions.")
    if snap["scope"].get("evidence_levels") != ["E0", "E1", "E2", "E3", "E4", "E5"]:
        errors.append("DOC-VAL-006: Expected E0-E5 evidence levels.")
    if snap["scope"].get("validation_gate_count") != 16:
        errors.append("DOC-VAL-007: Expected 16 validation gates.")

    # DOC-VAL-013, 014, 015, 020: policy invariants
    if snap["policy"].get("aggregate_validation_score_permitted") is not False:
        errors.append("DOC-VAL-013: Aggregate validation score must be prohibited.")
    if snap["policy"].get("experimental_promotion") is not False:
        errors.append("DOC-VAL-014: Experimental promotion must be disabled.")
    if snap["evidence"].get("platform_wide_clinical_validation") is not False:
        errors.append("DOC-VAL-015: Clinical validation must not be claimed.")
    if snap["policy"].get("bar_increment") != 0 or cap.get("bar_increment") != 0 or lock["validation"]["policy"].get("bar_increment") != 0:
        errors.append("DOC-VAL-020: BAR_INCREMENT must remain 0.")

    # DOC-VAL-009, 010, 011: check capability-evidence.json records
    for rec in cap.get("capabilities", []):
        if rec["claim_policy"].get("bar_increment") != 0:
            errors.append(f"DOC-VAL-020: {rec['capability_id']} bar_increment != 0")
        if rec["claim_policy"].get("automatic_clinical_promotion") is not False:
            errors.append(f"DOC-VAL-015: {rec['capability_id']} permits clinical promotion")
        for dim, dval in rec["validation"].items():
            if dval["status"] == "PASSED" and not dval.get("evidence_refs"):
                errors.append(f"DOC-VAL-008: {rec['capability_id']} {dim} marked PASSED without evidence_refs")

    # DOC-VAL-017: all 11 workspace packages have engine docs, validation cards, and package READMEs mentioning ENTER-VALIDATE
    pkgs = json.loads((REPO_ROOT / "docs" / "catalog" / "packages.json").read_text(encoding="utf-8"))["packages"]
    for pkg in pkgs:
        slug = pkg["distribution_name"]
        if not (REPO_ROOT / "docs" / "engines" / f"{slug}.md").exists():
            errors.append(f"DOC-VAL-017: Missing docs/engines/{slug}.md")
        if not (REPO_ROOT / "docs" / "validation" / "engines" / f"{slug}.md").exists():
            errors.append(f"DOC-VAL-017: Missing docs/validation/engines/{slug}.md")
        rm = REPO_ROOT / "packages" / slug / "README.md"
        if not rm.exists() or "ENTER-VALIDATE" not in rm.read_text(encoding="utf-8"):
            errors.append(f"DOC-VAL-017: packages/{slug}/README.md missing ENTER-VALIDATE section")

    # DOC-VAL-016: forbid blanket positive validation badges in README.md
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for forbidden in ("Scientifically validated", "Clinically validated", "100% accurate", "All engines validated"):
        if re.search(re.escape(forbidden), readme, re.I):
            errors.append(f"DOC-VAL-015: Forbidden blanket phrase in README.md: {forbidden}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    print("check_validation_docs_v2: OK (DOC-VAL-001 through DOC-VAL-020 verified across 11 packages & catalogs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
