"""Generate docs/catalog/retrieval-index.jsonl with ENTER-DOCS 2.0 validation-aware metadata."""

from __future__ import annotations

import json
import re
from _common import REPO_ROOT, parse_frontmatter

STUDY_RE = re.compile(r"\bEV-\d{3}\b")


def main() -> int:
    out = REPO_ROOT / "docs" / "catalog" / "retrieval-index.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    snap = json.loads((REPO_ROOT / "docs" / "catalog" / "validation-snapshot.json").read_text(encoding="utf-8"))
    val_rev = snap["programme"]["declared_commit"]
    target_rev_status = snap["target"]["revision_status"]

    records = []
    for p in sorted((REPO_ROOT / "docs").rglob("*.md")):
        rel = p.relative_to(REPO_ROOT).as_posix()
        text = p.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if not fm.get("document_id"):
            continue
        study_ids = sorted(set(STUDY_RE.findall(text)))
        is_exp = ("ADR-005" in text) or (fm.get("scope") == "experimental")
        records.append({
            "id": fm.get("document_id"),
            "title": fm.get("title"),
            "path": rel,
            "component": fm.get("component", "ENTER-Genomics"),
            "document_type": fm.get("document_type", "documentation"),
            "keywords": fm.get("keywords", []),
            "invariant_ids": fm.get("related_invariants", []),
            "source_revision": fm.get("source_revision"),
            "status": fm.get("status", "active"),
            "engine_id": fm.get("engine_id"),
            "capability_id": fm.get("capability_id"),
            "study_id": study_ids[0] if len(study_ids) == 1 else (study_ids or None),
            "validation_dimension": ["V1", "V2", "V3", "V4", "V5"] if "validation" in rel or "evidence" in rel else [],
            "evidence_level": None,
            "validation_status": target_rev_status,
            "target_revision": snap["target"]["documented_version"],
            "validation_revision": val_rev,
            "experimental_status": "ADR-005_QUARANTINED" if is_exp else "PRODUCTION_OR_GOVERNANCE",
            "claim_scope": "NO_AUTOMATIC_PROMOTION_BAR_INCREMENT_0",
            "limitations": ["TARGET_REVISION_UNVERIFIED", "CLINICAL_VALIDATION_NOT_ESTABLISHED"],
            "source_artifact": rel,
        })
    out.write_text("\n".join(json.dumps(r, sort_keys=True) for r in records) + "\n", encoding="utf-8")
    print(f"Generated docs/catalog/retrieval-index.jsonl ({len(records)} records).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
