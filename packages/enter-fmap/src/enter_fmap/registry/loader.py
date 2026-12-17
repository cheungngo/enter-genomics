"""Load and validate ENTER-FMAP TOML registries using stdlib tomllib."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

REQUIRED_REGISTRIES: tuple[str, ...] = (
    "capabilities.toml",
    "invariants.toml",
    "methods.toml",
    "manuscripts.toml",
    "limitations.toml",
    "decisions.toml",
    "proof_obligations.toml",
)


def find_package_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "registries").is_dir() and (parent / "pyproject.toml").is_file():
            return parent
    return Path.cwd()


def load_registry(name: str, package_root: Path | None = None) -> dict[str, Any]:
    root = package_root or find_package_root()
    fname = name if name.endswith(".toml") else f"{name}.toml"
    path = root / "registries" / fname
    with path.open("rb") as fh:
        return tomllib.load(fh)


def verify_registries(package_root: Path | None = None) -> dict[str, Any]:
    root = package_root or find_package_root()
    reg_dir = root / "registries"
    present: list[str] = []
    missing: list[str] = []
    parse_errors: list[str] = []
    for fname in REQUIRED_REGISTRIES:
        p = reg_dir / fname
        if not p.is_file():
            missing.append(fname)
            continue
        try:
            with p.open("rb") as fh:
                tomllib.load(fh)
            present.append(fname)
        except Exception as exc:
            parse_errors.append(f"{fname}: {exc}")
    return {
        "ok": len(missing) == 0 and len(parse_errors) == 0,
        "present": present,
        "missing": missing,
        "parse_errors": parse_errors,
    }


def inspect_registry_entry(entry_id: str, package_root: Path | None = None) -> dict[str, Any] | None:
    root = package_root or find_package_root()
    for fname in REQUIRED_REGISTRIES:
        p = root / "registries" / fname
        if not p.is_file():
            continue
        with p.open("rb") as fh:
            data = tomllib.load(fh)
        for key, value in data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict) and item.get("id") == entry_id:
                        return {"registry": fname, "section": key, "entry": item}
    return None
