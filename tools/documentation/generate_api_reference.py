"""Generate docs/reference/python-api.md deterministically from docs/catalog/public-api.json."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from _common import REPO_ROOT

API_JSON = REPO_ROOT / "docs" / "catalog" / "public-api.json"
OUT_MD = REPO_ROOT / "docs" / "reference" / "python-api.md"


def main() -> int:
    data = json.loads(API_JSON.read_text(encoding="utf-8"))
    by_pkg: dict[str, list[dict]] = defaultdict(list)
    for sym in data["symbols"]:
        by_pkg[sym["package"]].append(sym)

    lines = [
        "---",
        "document_id: REF-API-001",
        "title: ENTER-Genomics Public Python API Reference",
        "document_type: technical_reference",
        "component: ENTER-Genomics",
        "scope: repository",
        "status: active",
        'documentation_version: "1.0"',
        "source_revision: null",
        "keywords:",
        "  - python-api",
        "  - public-exports",
        "  - namespaces",
        "related_documents:",
        "  - README.md",
        "  - docs/catalog/public-api.json",
        "---",
        "",
        "# Public Python API Reference",
        "",
        f"This reference is generated from verified `__all__` exports across all eight Python namespaces ({data['symbol_count']} public symbols total). Full machine-readable signatures live in `docs/catalog/public-api.json`.",
        "",
        "## Namespace export counts",
        "",
        "| Package | Python namespace | Public symbol count |",
        "|---|---|---:|",
    ]
    pkg_order = ["enter-genomics", "enter-core", "enter-ldsc", "enter-magma", "enter-twas", "enter-coloc", "enter-mr", "cgr-enter"]
    for pkg in pkg_order:
        syms = by_pkg.get(pkg, [])
        ns = syms[0]["namespace"] if syms else pkg.replace("-", "_")
        lines.append(f"| `{pkg}` | `{ns}` | {len(syms)} |")
    lines.append("")

    # Detailed table for root enter-genomics namespace
    lines.extend([
        "## Root platform exports (`enter_genomics`)",
        "",
        "| Qualified name | Kind | Signature | Source |",
        "|---|---|---|---|",
    ])
    for s in by_pkg.get("enter-genomics", []):
        sig = f"`{s['signature']}`" if s["signature"] else "—"
        src = f"`{s['source']}`" if s["source"] else "—"
        lines.append(f"| `{s['qualified_name']}` | `{s['kind']}` | {sig} | {src} |")
    lines.append("")

    # Compact per-engine export listings
    for pkg in pkg_order[1:]:
        syms = by_pkg.get(pkg, [])
        ns = syms[0]["namespace"] if syms else pkg.replace("-", "_")
        lines.extend([
            f"## `{pkg}` (`{ns}`) — {len(syms)} public exports",
            "",
            "Verified top-level symbols (see `docs/catalog/public-api.json` for exact signatures and source paths):",
            "",
            ", ".join(f"`{s['symbol']}`" for s in syms),
            "",
        ])

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Generated {OUT_MD.relative_to(REPO_ROOT).as_posix()} ({data['symbol_count']} symbols).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
