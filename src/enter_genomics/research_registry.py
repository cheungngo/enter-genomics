"""Centralized ENTER-RESOLVE, ENTER-ATLAS, ENTER-SHIELD, ENTER-DISCRIMINATE, and ENTER-EVIDENCE research registry loader."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from enter_genomics.registry import find_repo_root

REQUIRED_RESEARCH_FILES: tuple[str, ...] = (
    "initiatives.toml",
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "resolution_invariants.toml",
    "research_capabilities.toml",
    "limitations.toml",
)

REQUIRED_ATLAS_FILES: tuple[str, ...] = (
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "invariants.toml",
    "capabilities.toml",
    "observation_states.toml",
    "interpretation_limits.toml",
    "annotation_families.toml",
    "measurement_families.toml",
    "benchmark_inventory.toml",
)

REQUIRED_SHIELD_FILES: tuple[str, ...] = (
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "invariants.toml",
    "capabilities.toml",
    "assessment_states.toml",
    "reference_methods.toml",
    "benchmark_inventory.toml",
    "interpretation_limits.toml",
)

REQUIRED_DISCRIMINATE_FILES: tuple[str, ...] = (
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "invariants.toml",
)

REQUIRED_EVIDENCE_FILES: tuple[str, ...] = (
    "programs.toml",
    "manuscripts.toml",
    "manuscript_transfers.toml",
    "proof_obligations.toml",
    "invariants.toml",
)


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def _atlas_dir(base: Path) -> Path:
    return base / "registries" / "research" / "atlas"


def _shield_dir(base: Path) -> Path:
    return base / "registries" / "research" / "shield"


def _discriminate_dir(base: Path) -> Path:
    return base / "registries" / "research" / "discriminate"


def _evidence_dir(base: Path) -> Path:
    return base / "registries" / "research" / "evidence"


def load_initiatives(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = base / "registries" / "research" / "initiatives.toml"
    if not path.exists():
        return []
    return list(_load_toml(path).get("initiatives", []))


def load_research_programs(
    repo_root: Path | None = None,
    *,
    include_atlas: bool = True,
    include_shield: bool = True,
    include_discriminate: bool = True,
    include_evidence: bool = True,
) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "programs.toml")
    progs = list(data.get("programs", []))
    for enabled, subdir in (
        (include_atlas, _atlas_dir(base)),
        (include_shield, _shield_dir(base)),
        (include_discriminate, _discriminate_dir(base)),
        (include_evidence, _evidence_dir(base)),
    ):
        if enabled and (subdir / "programs.toml").exists():
            progs.extend(_load_toml(subdir / "programs.toml").get("programs", []))
    return progs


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
    notes: list[str] = [str(ms.get("reconciliation_note", ""))]

    for subdir in (_atlas_dir(base), _shield_dir(base), _discriminate_dir(base), _evidence_dir(base)):
        if (subdir / "manuscripts.toml").exists():
            sub_ms = _load_toml(subdir / "manuscripts.toml")
            manuscripts.extend(sub_ms.get("manuscripts", []))
            if sub_ms.get("reconciliation_note"):
                notes.append(str(sub_ms["reconciliation_note"]))
        if (subdir / "manuscript_transfers.toml").exists():
            sub_tr = _load_toml(subdir / "manuscript_transfers.toml")
            transfers.extend(sub_tr.get("transfers", []))

    if research_id is not None:
        target = research_id.strip().upper()
        manuscripts = [m for m in manuscripts if str(m.get("target_program", "")).upper() == target]
        transfers = [t for t in transfers if str(t.get("target_program", "")).upper() == target]

    return {
        "distinct_manuscript_count": len(manuscripts),
        "reconciliation_note": " | ".join(n for n in notes if n),
        "manuscripts": manuscripts,
        "transfers": transfers,
    }


def load_proof_obligations(research_id: str | None = None, repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "proof_obligations.toml")
    obs = list(data.get("obligations", []))
    for subdir in (_atlas_dir(base), _shield_dir(base), _discriminate_dir(base), _evidence_dir(base)):
        if (subdir / "proof_obligations.toml").exists():
            obs.extend(_load_toml(subdir / "proof_obligations.toml").get("obligations", []))
    if research_id is not None:
        target = research_id.strip().upper()
        obs = [o for o in obs if str(o.get("program", "")).upper() == target]
    return obs


def load_resolution_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    data = _load_toml(base / "registries" / "research" / "resolution_invariants.toml")
    return list(data.get("invariants", []))


def load_atlas_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _atlas_dir(base) / "invariants.toml"
    return list(_load_toml(path).get("invariants", [])) if path.exists() else []


def load_shield_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _shield_dir(base) / "invariants.toml"
    return list(_load_toml(path).get("invariants", [])) if path.exists() else []


def load_discriminate_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _discriminate_dir(base) / "invariants.toml"
    return list(_load_toml(path).get("invariants", [])) if path.exists() else []


def load_evidence_invariants(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _evidence_dir(base) / "invariants.toml"
    return list(_load_toml(path).get("invariants", [])) if path.exists() else []


def load_atlas_capabilities(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _atlas_dir(base) / "capabilities.toml"
    return list(_load_toml(path).get("capabilities", [])) if path.exists() else []


def load_shield_capabilities(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = _shield_dir(base) / "capabilities.toml"
    return list(_load_toml(path).get("capabilities", [])) if path.exists() else []


def verify_research_registries(repo_root: Path | None = None) -> dict[str, Any]:
    base = repo_root or find_repo_root()
    rdir = base / "registries" / "research"
    adir = _atlas_dir(base)
    sdir = _shield_dir(base)
    ddir = _discriminate_dir(base)
    edir = _evidence_dir(base)

    missing = [f for f in REQUIRED_RESEARCH_FILES if not (rdir / f).exists()]
    atlas_missing = [f"atlas/{f}" for f in REQUIRED_ATLAS_FILES if not (adir / f).exists()]
    shield_missing = [f"shield/{f}" for f in REQUIRED_SHIELD_FILES if not (sdir / f).exists()]
    disc_missing = [f"discriminate/{f}" for f in REQUIRED_DISCRIMINATE_FILES if not (ddir / f).exists()]
    ev_missing = [f"evidence/{f}" for f in REQUIRED_EVIDENCE_FILES if not (edir / f).exists()]
    all_missing = missing + atlas_missing + shield_missing + disc_missing + ev_missing
    errors: list[str] = []
    if all_missing:
        return {"ok": False, "missing": all_missing, "errors": [f"Missing registries/research/{f}" for f in all_missing]}

    initiatives = load_initiatives(base)
    programs = load_research_programs(base)
    lineage = load_manuscript_lineage(repo_root=base)
    obligations = load_proof_obligations(repo_root=base)
    res_invariants = load_resolution_invariants(base)
    atlas_invariants = load_atlas_invariants(base)
    shield_invariants = load_shield_invariants(base)
    disc_invariants = load_discriminate_invariants(base)
    ev_invariants = load_evidence_invariants(base)

    prog_ids = {p["research_id"] for p in programs}
    for p in programs:
        if p.get("bar_increment") != 0:
            errors.append(f"{p['research_id']}: bar_increment must be 0")
        if p.get("experimental") and p.get("promotable"):
            errors.append(f"{p['research_id']}: experimental program cannot be promotable")

    ms_counts: dict[str, int] = {}
    for label, sub in (("resolve", rdir), ("atlas", adir), ("shield", sdir), ("discriminate", ddir), ("evidence", edir)):
        entries = _load_toml(sub / "manuscripts.toml").get("manuscripts", [])
        ids = [m.get("id") or m.get("manuscript_id") for m in entries]
        ms_counts[label] = len(ids)
        if len(ids) != len(set(ids)):
            errors.append(f"Duplicate manuscript IDs in {label}/manuscripts.toml")
        for m in entries:
            mid = str(m.get("id") or m.get("manuscript_id") or "")
            if mid.upper() == "EG-ALG-05" and str(m.get("transfer_maturity", "")).upper() != "WITHDRAWN":
                errors.append("EG-ALG-05 must remain permanently WITHDRAWN (EG-705).")
            if mid.startswith(("Host-C-", "HOST-C-", "Companion-Host-")) and m.get("genomic_transfer_allowed"):
                errors.append(f"{mid} is strictly documentary-only (EG-705).")

    for t in lineage["transfers"]:
        if t.get("target_program") not in prog_ids:
            errors.append(f"Transfer {t.get('id')} targets unknown program {t.get('target_program')}")
        if t.get("bar_increment") != 0:
            errors.append(f"Transfer {t.get('id')} must keep bar_increment=0")
        if t.get("transfer_status") == "PROVEN" and not t.get("target_proof_reviewed"):
            errors.append(f"Transfer {t.get('id')} cannot claim PROVEN without target_proof_reviewed")
        if t.get("numerical_constant_transferred") is True and not t.get("target_statistical_theorem_proved"):
            errors.append(f"Transfer {t.get('id')} cannot transfer numerical constants without target_statistical_theorem_proved")

    for o in obligations:
        if o.get("program") not in prog_ids:
            errors.append(f"Obligation {o.get('id')} references unknown program {o.get('program')}")

    return {
        "ok": len(errors) == 0,
        "missing": [],
        "errors": errors,
        "initiative_count": len(initiatives),
        "program_count": len(programs),
        "manuscript_count": sum(ms_counts.values()),
        "transfer_count": len(lineage["transfers"]),
        "obligation_count": len(obligations),
        "invariant_count": (
            len(res_invariants)
            + len(atlas_invariants)
            + len(shield_invariants)
            + len(disc_invariants)
            + len(ev_invariants)
        ),
        "atlas": {
            "program_count": sum(1 for p in programs if str(p["research_id"]).startswith("ATLAS-")),
            "manuscript_count": ms_counts["atlas"],
            "obligation_count": sum(1 for o in obligations if str(o["program"]).startswith("ATLAS-")),
            "invariant_count": len(atlas_invariants),
        },
        "shield": {
            "program_count": sum(1 for p in programs if str(p["research_id"]).startswith("SHIELD-")),
            "manuscript_count": ms_counts["shield"],
            "obligation_count": sum(1 for o in obligations if str(o["program"]).startswith("SHIELD-")),
            "invariant_count": len(shield_invariants),
        },
        "discriminate": {
            "program_count": sum(1 for p in programs if str(p["research_id"]).startswith("DISC-")),
            "manuscript_count": ms_counts["discriminate"],
            "obligation_count": sum(1 for o in obligations if str(o["program"]).startswith("DISC-")),
            "invariant_count": len(disc_invariants),
        },
        "evidence": {
            "program_count": sum(1 for p in programs if str(p["research_id"]).startswith("EV-")),
            "manuscript_count": ms_counts["evidence"],
            "obligation_count": sum(1 for o in obligations if str(o["program"]).startswith("EV-")),
            "invariant_count": len(ev_invariants),
        },
    }
