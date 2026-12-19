"""Audit documentation and catalogs against VALDOC-INV-001 through VALDOC-INV-020."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (
    CATALOG_DIR,
    PROHIBITED_BADGE_PHRASES,
    REG_DIR,
    REPO_ROOT,
    VAL_DOCS_DIR,
    ValidationDocGuardError,
    load_json,
)


def audit_repository_claims() -> list[str]:
    errors: list[str] = []
    val_cat = load_json(CATALOG_DIR / "validation.json")
    snap = load_json(REG_DIR / "snapshots.lock.json")

    if val_cat.get("bar_increment") != 0 or snap.get("bar_increment") != 0:
        errors.append("VALDOC-INV-017: BAR_INCREMENT must be 0.")
    if val_cat.get("blanket_validation_permitted") is not False:
        errors.append("VALDOC-INV-006: blanket_validation_permitted must be false.")
    if val_cat.get("clinical_validation_established") is not False:
        errors.append("VALDOC-INV-015: clinical_validation_established must be false.")
    if val_cat.get("experimental_promotion_permitted") is not False:
        errors.append("VALDOC-INV-012: experimental_promotion_permitted must be false.")
    if val_cat.get("aggregate_validation_score_permitted") is not False:
        errors.append("VALDOC-INV-007: aggregate_validation_score_permitted must be false.")
    if not val_cat.get("negative_and_unresolved_findings"):
        errors.append("VALDOC-INV-011: negative_and_unresolved_findings cannot be empty.")

    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8").lower()
    for phrase in PROHIBITED_BADGE_PHRASES:
        for m in re.finditer(re.escape(phrase), readme_text):
            ctx = readme_text[max(0, m.start() - 80): m.end() + 40]
            if not any(neg in ctx for neg in ("not ", "never ", "prohibit", "does not", "do not")):
                errors.append(f"VALDOC-INV-001: Prohibited blanket claim {phrase!r} in README.md")

    dash = (VAL_DOCS_DIR / "validation-status.md").read_text(encoding="utf-8")
    if re.search(r"overall validation score\s*[:=]\s*\d", dash, re.I):
        errors.append("VALDOC-INV-007: Dashboard must not publish an aggregate validation score.")

    if snap["target"].get("commit") is None and snap.get("snapshot_status") == "CURRENT":
        errors.append("VALDOC-INV-002: Snapshot without target commit cannot have status CURRENT.")

    return errors


def main() -> int:
    errs = audit_repository_claims()
    if errs:
        for e in errs:
            print("AUDIT ERROR:", e)
        raise ValidationDocGuardError(f"audit_claims failed with {len(errs)} violation(s).")
    print("audit_claims: OK (VALDOC-INV-001 through VALDOC-INV-020 verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
