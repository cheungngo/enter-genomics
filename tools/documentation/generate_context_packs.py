"""Validate and emit docs/catalog/context-packs.json matching docs/llm/context-packs.md."""

from __future__ import annotations

from _common import REPO_ROOT, write_json

PACKS = {
    "schema_version": "1.0.0",
    "packs": {
        "pack_a_minimal": {
            "name": "Minimal project understanding",
            "target_tokens": "2000-4000",
            "files": ["llms.txt", "docs/llm/project-context.md", "docs/implementation-status.md", "docs/known-limitations.md"],
        },
        "pack_b_development": {
            "name": "Software development",
            "target_tokens": "5000-10000",
            "files": ["AGENTS.md", "CONTRIBUTING.md", "docs/architecture/overview.md", "docs/architecture/repository-map.md", "docs/development/coding-conventions.md", "docs/development/testing.md", "docs/governance/scientific-invariants.md"],
        },
        "pack_c_debugging": {
            "name": "Debugging",
            "target_tokens": "4000-8000",
            "files": ["docs/llm/debugging-context.md", "docs/architecture/execution-lifecycle.md", "docs/reference/error-codes.md", "docs/reference/status-codes.md", "docs/development/debugging.md", "docs/development/testing.md", "docs/known-limitations.md"],
        },
        "pack_d_governance": {
            "name": "Governance and interpretation",
            "target_tokens": "5000-10000",
            "files": ["docs/governance/overview.md", "docs/governance/scientific-invariants.md", "docs/governance/evidence-model.md", "docs/governance/claims-policy.md", "docs/governance/interpretation-boundaries.md", "docs/governance/experimental-quarantine.md", "docs/governance/seven-ledgers.md"],
        },
        "pack_e_package_maintenance": {
            "name": "Package maintenance",
            "target_tokens": "4000-8000",
            "files": ["AGENTS.md", "docs/architecture/package-boundaries.md", "docs/architecture/compatibility.md", "docs/development/package-maintenance.md", "docs/engines/index.md"],
        },
        "pack_f_documentation": {
            "name": "Documentation authoring",
            "target_tokens": "4000-8000",
            "files": ["README.md", "docs/documentation-policy.md", "docs/llm/source-of-truth.md", "docs/development/documentation.md", "docs/catalog/documentation.json"],
        },
    },
}


def main() -> int:
    for pack_id, pack in PACKS["packs"].items():
        missing = [f for f in pack["files"] if not (REPO_ROOT / f).exists()]
        if missing:
            raise FileNotFoundError(f"Context pack {pack_id} references missing files: {missing}")
    write_json(REPO_ROOT / "docs" / "catalog" / "context-packs.json", PACKS)
    print(f"Generated docs/catalog/context-packs.json ({len(PACKS['packs'])} packs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
