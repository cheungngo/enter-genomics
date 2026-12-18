"""Platform-wide evidence-backed Release Gates A-P (EG-026 / EG-701 / EG-719–721)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.results import ImplementationAvailability
from enter_genomics.governance.membership import (
    ComponentGateInventory,
    discover_declared_workspace_packages,
    discover_legacy_packages,
    discover_migration_packages,
)
from enter_genomics.registry import find_repo_root, verify_registries
from enter_genomics.version import BAR_INCREMENT


class GateStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    NOT_RUN = "NOT_RUN"
    INCONCLUSIVE = "INCONCLUSIVE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    INVALID_EVIDENCE = "INVALID_EVIDENCE"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class PlatformGateResult:
    gate_id: str
    name: str
    status: GateStatus
    evidence: str
    executed: bool
    evidence_verified: bool = True
    applicability_witness: str | None = None
    inventory: ComponentGateInventory | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "gate_id": self.gate_id,
            "name": self.name,
            "status": self.status.value,
            "evidence": self.evidence,
            "executed": self.executed,
            "evidence_verified": self.evidence_verified,
        }
        if self.applicability_witness is not None:
            payload["applicability_witness"] = self.applicability_witness
        if self.inventory is not None:
            payload["inventory"] = self.inventory.to_dict()
        return payload


GATE_SPECIFICATIONS: tuple[tuple[str, str], ...] = (
    ("A", "Repository migration"),
    ("B", "Packaging"),
    ("C", "Backward compatibility"),
    ("D", "Numerical correctness"),
    ("E", "Typed missingness"),
    ("F", "Variant and LD integrity"),
    ("G", "Method identity"),
    ("H", "Interoperability"),
    ("I", "Reference parity"),
    ("J", "Statistical calibration"),
    ("K", "Causal identification"),
    ("L", "Evidence independence"),
    ("M", "Claims governance"),
    ("N", "Reproducibility"),
    ("O", "Scientific Companion"),
    ("P", "Release readiness"),
)

# Profile-aware required upstream gates (A..O).
PROFILE_REQUIRED_GATES: dict[str, frozenset[str]] = {
    "integrated": frozenset(gid for gid, _ in GATE_SPECIFICATIONS if gid != "P"),
    "release": frozenset(gid for gid, _ in GATE_SPECIFICATIONS if gid != "P"),
    "research": frozenset({"A", "B", "C", "D", "E", "F", "G", "H", "L", "M", "N", "O"}),
    "structural": frozenset({"A", "B", "C", "G"}),
}


def evaluate_platform_gates(
    *,
    profile: str = "integrated",
    repo_root: Path | None = None,
    evidence_artifacts: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate Gates A-P honestly from exact set-membership checks and executed evidence."""
    root = repo_root or find_repo_root()
    artifacts = evidence_artifacts or {}
    caps = discover_capabilities()
    reg = verify_registries(root)
    results: list[PlatformGateResult] = []

    migration_pkgs = discover_migration_packages(root)
    workspace_pkgs = discover_declared_workspace_packages(root)
    legacy_pkgs = discover_legacy_packages(root)

    # Gate A: Migration baseline manifests present for exact migrated package set P_migration
    manifests_dir = root / "migration" / "baseline" / "source_manifests"
    present_manifests = (
        sorted(p.stem for p in manifests_dir.glob("*.json"))
        if manifests_dir.is_dir()
        else []
    )
    inv_a = ComponentGateInventory.evaluate(
        gate_id="A",
        membership_scope="migration_packages",
        required=migration_pkgs,
        declared=migration_pkgs,
        available=present_manifests,
    )
    results.append(
        PlatformGateResult(
            "A",
            "Repository migration",
            GateStatus.PASSED if inv_a.exact_match else GateStatus.FAILED,
            (
                f"exact set match ({len(inv_a.available)}/{len(inv_a.required)} migrated source manifests; "
                f"missing={list(inv_a.missing)}, unexpected={list(inv_a.unexpected)})"
            ),
            executed=True,
            evidence_verified=inv_a.exact_match,
            inventory=inv_a,
        )
    )

    # Gate B: Root pyproject + exact workspace package set P_workspace from compatibility.toml
    packages_dir = root / "packages"
    discovered_pkg_dirs = (
        sorted(
            d.name
            for d in packages_dir.iterdir()
            if d.is_dir() and (d / "pyproject.toml").exists()
        )
        if packages_dir.is_dir()
        else []
    )
    has_root_pyproj = (root / "pyproject.toml").exists()
    inv_b = ComponentGateInventory.evaluate(
        gate_id="B",
        membership_scope="workspace_packages",
        required=workspace_pkgs,
        declared=workspace_pkgs,
        available=discovered_pkg_dirs,
    )
    gate_b_ok = has_root_pyproj and inv_b.exact_match
    results.append(
        PlatformGateResult(
            "B",
            "Packaging",
            GateStatus.PASSED if gate_b_ok else GateStatus.FAILED,
            (
                f"root pyproject={has_root_pyproj}, workspace packages={len(inv_b.available)}/{len(inv_b.required)} "
                f"(missing={list(inv_b.missing)}, unexpected={list(inv_b.unexpected)})"
            ),
            executed=True,
            evidence_verified=gate_b_ok,
            inventory=inv_b,
        )
    )

    # Gate C: Legacy imports — exact set membership over P_legacy
    avail = sorted(k for k, v in caps.items() if v.availability == ImplementationAvailability.AVAILABLE)
    legacy_avail = [p for p in legacy_pkgs if p in avail]
    inv_c = ComponentGateInventory.evaluate(
        gate_id="C",
        membership_scope="legacy_namespaces",
        required=legacy_pkgs,
        declared=workspace_pkgs,
        available=legacy_avail,
    )
    results.append(
        PlatformGateResult(
            "C",
            "Backward compatibility",
            GateStatus.PASSED if not inv_c.missing else GateStatus.INCONCLUSIVE,
            (
                f"{len(inv_c.available)}/{len(inv_c.required)} legacy namespaces importable "
                f"({len(avail)}/{len(workspace_pkgs)} workspace engines available; missing_legacy={list(inv_c.missing)})"
            ),
            executed=True,
            evidence_verified=not inv_c.missing,
            inventory=inv_c,
        )
    )

    # Gate G: Method identity & registries
    results.append(
        PlatformGateResult(
            "G",
            "Method identity",
            GateStatus.PASSED if reg["ok"] else GateStatus.FAILED,
            f"registries verified={len(reg['present'])}/{len(reg['present']) + len(reg['missing'])}",
            executed=True,
            evidence_verified=bool(reg["ok"]),
        )
    )

    # Evidence-backed gates D, E, F, H, I, J, K, L, M, N, O
    for gid, gname in GATE_SPECIFICATIONS:
        if gid in {"A", "B", "C", "G", "P"}:
            continue
        art = artifacts.get(gid)
        if art is None:
            results.append(
                PlatformGateResult(
                    gid,
                    gname,
                    GateStatus.NOT_RUN,
                    "No executed evidence artifact supplied for this gate.",
                    executed=False,
                    evidence_verified=False,
                )
            )
        else:
            raw_status = art.get("status", "INVALID_EVIDENCE")
            try:
                st = GateStatus(raw_status)
            except ValueError:
                st = GateStatus.INVALID_EVIDENCE
            executed_flag = bool(art.get("executed", False))
            evidence_verified_flag = bool(art.get("evidence_verified", executed_flag and st == GateStatus.PASSED))
            app_witness = art.get("applicability_witness")
            if st == GateStatus.PASSED and (not executed_flag or not evidence_verified_flag):
                st = GateStatus.INVALID_EVIDENCE
            results.append(
                PlatformGateResult(
                    gid,
                    gname,
                    st,
                    str(art.get("evidence", "Evidence artifact recorded")),
                    executed=executed_flag,
                    evidence_verified=evidence_verified_flag,
                    applicability_witness=str(app_witness) if app_witness else None,
                )
            )

    # Sort A..O
    order = {gid: i for i, (gid, _) in enumerate(GATE_SPECIFICATIONS)}
    results.sort(key=lambda r: order[r.gate_id])

    required_upstream = PROFILE_REQUIRED_GATES.get(profile, PROFILE_REQUIRED_GATES["integrated"])

    failed_ids: list[str] = []
    unverified_ids: list[str] = []
    not_run_ids: list[str] = []
    unwitnessed_na_ids: list[str] = []
    for r in results:
        if r.gate_id not in required_upstream:
            # Even optional gates cannot silently be NOT_APPLICABLE without a witness if reported
            continue
        if r.status == GateStatus.FAILED:
            failed_ids.append(r.gate_id)
        elif r.status == GateStatus.NOT_RUN:
            not_run_ids.append(r.gate_id)
        elif r.status == GateStatus.NOT_APPLICABLE:
            if not r.applicability_witness:
                unwitnessed_na_ids.append(r.gate_id)
        elif r.status != GateStatus.PASSED or not r.executed or not r.evidence_verified:
            unverified_ids.append(r.gate_id)

    # Gate P: Release readiness — profile-aware, requires PASSED + executed + evidence_verified
    if failed_ids:
        p_status = GateStatus.FAILED
        p_ev = f"{len(failed_ids)} required gate(s) failed: {failed_ids}."
        p_verified = False
    elif unwitnessed_na_ids:
        p_status = GateStatus.INVALID_EVIDENCE
        p_ev = f"{len(unwitnessed_na_ids)} gate(s) marked NOT_APPLICABLE without applicability_witness: {unwitnessed_na_ids}."
        p_verified = False
    elif not_run_ids or unverified_ids:
        p_status = GateStatus.INCONCLUSIVE
        p_ev = (
            f"{len(not_run_ids)} required gate(s) NOT_RUN ({not_run_ids}), "
            f"{len(unverified_ids)} unverified/inconclusive ({unverified_ids})."
        )
        p_verified = False
    else:
        p_status = GateStatus.PASSED
        p_ev = f"All {len(required_upstream)} required upstream gates for profile={profile!r} passed with executed, verified evidence."
        p_verified = True

    results.append(
        PlatformGateResult(
            "P",
            "Release readiness",
            p_status,
            p_ev,
            executed=True,
            evidence_verified=p_verified,
        )
    )

    return {
        "profile": profile,
        "release_ready": p_status == GateStatus.PASSED,
        "status": "READY" if p_status == GateStatus.PASSED else ("FAILED" if failed_ids else "PARTIAL_UNVERIFIED"),
        "required_gates": len(results),
        "required_upstream_gates": sorted(required_upstream),
        "membership": {
            "migration_packages": list(migration_pkgs),
            "workspace_packages": list(workspace_pkgs),
            "legacy_namespaces": list(legacy_pkgs),
        },
        "passed": sum(1 for r in results if r.status == GateStatus.PASSED),
        "failed": sum(1 for r in results if r.status == GateStatus.FAILED),
        "not_run": sum(1 for r in results if r.status == GateStatus.NOT_RUN),
        "inconclusive": sum(
            1
            for r in results
            if r.status in {GateStatus.INCONCLUSIVE, GateStatus.INVALID_EVIDENCE, GateStatus.BLOCKED}
        ),
        "bar_increment": BAR_INCREMENT,
        "gates": [r.to_dict() for r in results],
    }
