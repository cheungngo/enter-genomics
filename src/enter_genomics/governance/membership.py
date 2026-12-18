"""Canonical workspace, migration, and legacy package membership inventory (EG-701 / EG-719–721).

Separates three distinct package sets so workspace-native packages (such as
``enter-fmap`` and ``enter-prs``) never require fabricated migration manifests,
while Gates A, B, and C check exact set-membership equality rather than fragile
integer counts.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from enter_genomics.registry import find_repo_root

# Original 7 imported repositories that carry migration manifests under
# migration/baseline/source_manifests/<pkg>.json and legacy namespace obligations.
MIGRATION_PACKAGES: frozenset[str] = frozenset({
    "enter-core",
    "enter-ldsc",
    "enter-magma",
    "enter-twas",
    "enter-coloc",
    "enter-mr",
    "cgr-enter",
})

LEGACY_NAMESPACES: frozenset[str] = MIGRATION_PACKAGES


@dataclass(frozen=True)
class ComponentGateInventory:
    """Exact set-membership comparison for a platform governance gate."""

    gate_id: str
    membership_scope: str
    required: tuple[str, ...]
    declared: tuple[str, ...]
    available: tuple[str, ...]
    missing: tuple[str, ...]
    unexpected: tuple[str, ...]

    @property
    def exact_match(self) -> bool:
        return len(self.missing) == 0 and len(self.unexpected) == 0

    @classmethod
    def evaluate(
        cls,
        *,
        gate_id: str,
        membership_scope: str,
        required: Iterable[str],
        available: Iterable[str],
        declared: Iterable[str] | None = None,
    ) -> "ComponentGateInventory":
        req_set = frozenset(str(x) for x in required)
        decl_set = frozenset(str(x) for x in (declared if declared is not None else req_set))
        avail_set = frozenset(str(x) for x in available)
        missing = tuple(sorted(req_set - avail_set))
        unexpected = tuple(sorted(avail_set - decl_set))
        return cls(
            gate_id=gate_id,
            membership_scope=membership_scope,
            required=tuple(sorted(req_set)),
            declared=tuple(sorted(decl_set)),
            available=tuple(sorted(avail_set)),
            missing=missing,
            unexpected=unexpected,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "membership_scope": self.membership_scope,
            "required": list(self.required),
            "declared": list(self.declared),
            "available": list(self.available),
            "missing": list(self.missing),
            "unexpected": list(self.unexpected),
            "exact_match": self.exact_match,
        }


def discover_declared_workspace_packages(repo_root: Path | None = None) -> tuple[str, ...]:
    """Read canonical declared workspace packages from compatibility.toml (fallback: pyproject.toml)."""
    root = repo_root or find_repo_root()
    compat_path = root / "compatibility.toml"
    if compat_path.exists():
        with compat_path.open("rb") as fh:
            data = tomllib.load(fh)
        components = data.get("components", {})
        if isinstance(components, dict) and components:
            return tuple(sorted(str(k) for k in components.keys()))

    pyproject_path = root / "pyproject.toml"
    if pyproject_path.exists():
        with pyproject_path.open("rb") as fh:
            data = tomllib.load(fh)
        uv_sources = data.get("tool", {}).get("uv", {}).get("sources", {})
        if isinstance(uv_sources, dict) and uv_sources:
            return tuple(sorted(str(k) for k in uv_sources.keys()))

    return tuple(sorted(MIGRATION_PACKAGES))


def discover_migration_packages(repo_root: Path | None = None) -> tuple[str, ...]:
    """Return the canonical set of originally migrated packages requiring source manifests."""
    root = repo_root or find_repo_root()
    mig_path = root / "registries" / "migration.json"
    if mig_path.exists():
        import json

        data = json.loads(mig_path.read_text(encoding="utf-8"))
        pkgs = data.get("migrated_packages") or data.get("packages")
        if isinstance(pkgs, list) and pkgs:
            names = [str(p["name"] if isinstance(p, dict) else p) for p in pkgs]
            if names:
                return tuple(sorted(set(names)))
    return tuple(sorted(MIGRATION_PACKAGES))


def discover_legacy_packages(repo_root: Path | None = None) -> tuple[str, ...]:
    """Return packages carrying legacy namespace backward-compatibility obligations."""
    return discover_migration_packages(repo_root)
