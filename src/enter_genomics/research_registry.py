"""Centralized ENTER-RESOLVE research-program, manuscript-lineage, and obligation registry loader."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from enter_genomics.registry import find_repo_root

REQUIRED_RESEARCH_FILES: tuple[str, ...] = (
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "resolution_invariants.toml",
    "research_capabilities.toml",
    "limitations.toml",
)


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def load_research_programs(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "programs.toml")
    return list(data.get("programs", []))


def get_research_program(research_id: str, repo_root: Path | None = None) -> dict[str, Any]:
    target = research_id.strip().upper()
    for prog in load_research_programs(repo_root):
        if str(prog.get("research_id", "")).upper() == target:
            return prog
    raise KeyError(f"Unknown research program: {research_id!r}")


def load_manuscript_lineage(research_id: str | None = None, repo_root: Path | None = None) -> dict[str, Any]:
    base = repo_root or find_repo_root()
    ms = _load_toml(base / "registries" / "research" / "manuscripts.toml")
    tr = _load_toml(base / "registries" / "research" / "manuscript_transfers.toml")
    manuscripts = list(ms.get("manuscripts", []))
    transfers = list(tr.get("transfers", []))
    if research_id is not None:
        target = research_id.strip().upper()
        manuscripts = [m for m in manuscripts if str(m.get("target_program", "")).upper() == target]
        transfers = [t for t in transfers if str(t.get("target_program", "")).upper() == target]
    return {
        "distinct_manuscript_count": len(manuscripts),
        "reconciliation_note": ms.get("reconciliation_note", ""),
        "manuscripts": manuscripts,
        "transfers": transfers,
    }


def load_proof_obligations(research_id: str | None = None, repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "proof_obligations.toml")
    obs = list(data.get("obligations", []))
    if research_id is not None:
        target = research_id.strip().upper()
        obs = [o for o in obs if str(o.get("program", "")).upper() == target]
    return obs


def load_resolution_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "resolution_invariants.toml")
    return list(data.get("invariants", []))


def verify_research_registries(repo_root: Path | None = None) -> dict[str, Any]:
    base = repo_root or find_repo_root()
    rdir = base / "registries" / "research"
    missing = [f for f in REQUIRED_RESEARCH_FILES if not (rdir / f).exists()]
    errors: list[str] = []
    if missing:
        return {"ok": False, "missing": missing, "errors": [f"Missing registries/research/{f}" for f in missing]}

    programs = load_research_programs(base)
    lineage = load_manuscript_lineage(repo_root=base)
    obligations = load_proof_obligations(repo_root=base)
    invariants = load_resolution_invariants(base)

    prog_ids = {p["research_id"] for p in programs}
    for p in programs:
        if p.get("bar_increment") != 0:
            errors.append(f"{p['research_id']}: bar_increment must be 0")
        if p.get("experimental") and p.get("promotable"):
            errors.append(f"{p['research_id']}: experimental program cannot be promotable")

    ms_ids = [m["id"] for m in lineage["manuscripts"]]
    if len(ms_ids) != len(set(ms_ids)):
        errors.append("Duplicate manuscript IDs in manuscripts.toml")

    for t in lineage["transfers"]:
        if t.get("target_program") not in prog_ids:
            errors.append(f"Transfer {t.get('id')} targets unknown program {t.get('target_program')}")
        if t.get("bar_increment") != 0:
            errors.append(f"Transfer {t.get('id')} must keep bar_increment=0")
        if t.get("transfer_status") == "PROVEN" and not t.get("target_proof_reviewed"):
            errors.append(f"Transfer {t.get('id')} cannot claim PROVEN without target_proof_reviewed")

    for o in obligations:
        if o.get("program") not in prog_ids:
            errors.append(f"Obligation {o.get('id')} references unknown program {o.get('program')}")

    return {
        "ok": len(errors) == 0,
        "missing": [],
        "errors": errors,
        "program_count": len(programs),
        "manuscript_count": len(ms_ids),
        "transfer_count": len(lineage["transfers"]),
        "obligation_count": len(obligations),
        "invariant_count": len(invariants),
    }
