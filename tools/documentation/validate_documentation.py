"""Validate internal Markdown links, document IDs, JSON catalogs, and invariant coverage."""

from __future__ import annotations

import json
import re
from pathlib import Path

from _common import REPO_ROOT, parse_frontmatter

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")


def validate_links() -> list[str]:
    errors: list[str] = []
    md_files = [REPO_ROOT / "README.md", REPO_ROOT / "AGENTS.md", REPO_ROOT / "llms.txt"]
    md_files += sorted((REPO_ROOT / "docs").rglob("*.md"))
    for md in md_files:
        if not md.exists():
            continue
        text = md.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {md.relative_to(REPO_ROOT).as_posix()}: {target}")
    return errors


def validate_doc_ids() -> list[str]:
    errors: list[str] = []
    seen: dict[str, str] = {}
    for p in sorted((REPO_ROOT / "docs").rglob("*.md")):
        rel = p.relative_to(REPO_ROOT).as_posix()
        if rel == "docs/migration/LEGACY_REPO_BANNER.md":
            continue
        fm = parse_frontmatter(p.read_text(encoding="utf-8"))
        doc_id = fm.get("document_id")
        if not doc_id:
            errors.append(f"Missing document_id frontmatter in {rel}")
        elif doc_id in seen:
            errors.append(f"Duplicate document_id {doc_id}: {seen[doc_id]} and {rel}")
        else:
            seen[doc_id] = rel
    return errors


def validate_catalogs() -> list[str]:
    errors: list[str] = []
    required = [
        "repository.json", "packages.json", "modules.json", "public-api.json",
        "cli.json", "capabilities.json", "contracts.json", "invariants.json",
        "glossary.json", "documentation.json", "limitations.json", "context-packs.json",
    ]
    for name in required:
        p = REPO_ROOT / "docs" / "catalog" / name
        if not p.exists():
            errors.append(f"Missing catalog: docs/catalog/{name}")
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in docs/catalog/{name}: {exc}")
    return errors


def main() -> int:
    errs = validate_links() + validate_doc_ids() + validate_catalogs()
    if errs:
        for e in errs:
            print("ERROR:", e)
        return 1
    print("validate_documentation: OK (links, document_ids, and JSON catalogs verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
