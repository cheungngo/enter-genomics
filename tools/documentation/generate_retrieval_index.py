"""Generate docs/catalog/retrieval-index.jsonl from Markdown documents with frontmatter."""

from __future__ import annotations

import json
from _common import REPO_ROOT, parse_frontmatter


def main() -> int:
    out = REPO_ROOT / "docs" / "catalog" / "retrieval-index.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    records = []
    for p in sorted((REPO_ROOT / "docs").rglob("*.md")):
        rel = p.relative_to(REPO_ROOT).as_posix()
        fm = parse_frontmatter(p.read_text(encoding="utf-8"))
        if not fm.get("document_id"):
            continue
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
        })
    out.write_text("\n".join(json.dumps(r, sort_keys=True) for r in records) + "\n", encoding="utf-8")
    print(f"Generated docs/catalog/retrieval-index.jsonl ({len(records)} records).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
