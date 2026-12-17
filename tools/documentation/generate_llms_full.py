"""Generate optional consolidated llms-full.txt bundle from core documentation."""

from __future__ import annotations

from _common import REPO_ROOT

INCLUDED = [
    "llms.txt",
    "AGENTS.md",
    "README.md",
    "docs/implementation-status.md",
    "docs/known-limitations.md",
    "docs/llm/project-context.md",
    "docs/llm/source-of-truth.md",
    "docs/llm/task-routing.md",
    "docs/llm/common-mistakes.md",
    "docs/governance/scientific-invariants.md",
    "docs/governance/seven-ledgers.md",
    "docs/reference/cli.md",
]


def main() -> int:
    parts = ["# ENTER-Genomics — Consolidated LLM Documentation Bundle (`llms-full.txt`)\n"]
    for rel in INCLUDED:
        p = REPO_ROOT / rel
        if p.exists():
            parts.append(f"\n================================================================================\nFILE: {rel}\n================================================================================\n")
            parts.append(p.read_text(encoding="utf-8").strip() + "\n")
    (REPO_ROOT / "llms-full.txt").write_text("\n".join(parts), encoding="utf-8")
    print(f"Generated llms-full.txt from {len(INCLUDED)} core documents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
