"""Platform-wide evidence-backed Release Gates A-P (EG-026)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.results import ImplementationAvailability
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

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "name": self.name,
            "status": self.status.value,
            "evidence": self.evidence,
            "executed": self.executed,
        }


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


def evaluate_platform_gates(
    *,
    profile: str = "integrated",
    repo_root: Path | None = None,
    evidence_artifacts: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate Gates A-P honestly from real checks and supplied evidence artifacts."""
    root = repo_root or find_repo_root()
    artifacts = evidence_artifacts or {}
    caps = discover_capabilities()
    reg = verify_registries(root)
    results: list[PlatformGateResult] = []

    # Gate A: Migration baseline manifests present for all 7 packages
    manifests_dir = root / "migration" / "baseline" / "source_manifests"
    expected_pkgs = ["enter-core", "enter-ldsc", "enter-magma", "enter-twas", "enter-coloc", "enter-mr", "cgr-enter"]
    found_manifests = [p for p in expected_pkgs if (manifests_dir / f"{p}.json").exists()]
    results.append(
        PlatformGateResult(
            "A", "Repository migration",
            GateStatus.PASSED if len(found_manifests) == 7 else GateStatus.FAILED,
            f"{len(found_manifests)}/7 source manifests verified in migration/baseline/source_manifests/",
            executed=True,
        )
    )

    # Gate B: Root pyproject + all 7 packages present
    found_pkgs = [p for p in expected_pkgs if (root / "packages" / p / "pyproject.toml").exists()]
    has_root_pyproj = (root / "pyproject.toml").exists()
    results.append(
        PlatformGateResult(
            "B", "Packaging",
            GateStatus.PASSED if (has_root_pyproj and len(found_pkgs) == 7) else GateStatus.FAILED,
            f"root pyproject={has_root_pyproj}, member packages={len(found_pkgs)}/7",
            executed=True,
        )
    )

    # Gate C: Legacy imports
    avail = [k for k, v in caps.items() if v.availability == ImplementationAvailability.AVAILABLE]
    legacy_avail = [p for p in expected_pkgs if p in avail]
    results.append(
        PlatformGateResult(
            "C", "Backward compatibility",
            GateStatus.PASSED if len(legacy_avail) == 7 else GateStatus.INCONCLUSIVE,
            f"{len(legacy_avail)}/7 legacy namespaces importable ({len(avail)} total engines available)",
            executed=True,
        )
    )

    # Gate G: Method identity & registries
    results.append(
        PlatformGateResult(
            "G", "Method identity",
            GateStatus.PASSED if reg["ok"] else GateStatus.FAILED,
            f"registries verified={len(reg['present'])}/{len(reg['present']) + len(reg['missing'])}",
            executed=True,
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
                    gid, gname, GateStatus.NOT_RUN,
                    "No executed evidence artifact supplied for this gate.",
                    executed=False,
                )
            )
        else:
            st = GateStatus(art.get("status", "INVALID_EVIDENCE"))
            results.append(
                PlatformGateResult(
                    gid, gname, st,
                    str(art.get("evidence", "Evidence artifact recorded")),
                    executed=bool(art.get("executed", True)),
                )
            )

    # Sort A..O
    order = {gid: i for i, (gid, _) in enumerate(GATE_SPECIFICATIONS)}
    results.sort(key=lambda r: order[r.gate_id])

    passed = sum(1 for r in results if r.status == GateStatus.PASSED)
    failed = sum(1 for r in results if r.status == GateStatus.FAILED)
    not_run = sum(1 for r in results if r.status == GateStatus.NOT_RUN)
    inconclusive = sum(1 for r in results if r.status in {GateStatus.INCONCLUSIVE, GateStatus.INVALID_EVIDENCE, GateStatus.BLOCKED})

    # Gate P: Release readiness — only passes when all 15 upstream gates pass
    if failed > 0:
        p_status = GateStatus.FAILED
        p_ev = f"{failed} gate(s) failed."
    elif not_run > 0 or inconclusive > 0:
        p_status = GateStatus.INCONCLUSIVE
        p_ev = f"{not_run} gate(s) NOT_RUN, {inconclusive} inconclusive."
    else:
        p_status = GateStatus.PASSED
        p_ev = "All 15 upstream platform gates passed with executed evidence."

    results.append(PlatformGateResult("P", "Release readiness", p_status, p_ev, executed=True))

    return {
        "profile": profile,
        "release_ready": p_status == GateStatus.PASSED,
        "status": "READY" if p_status == GateStatus.PASSED else ("FAILED" if failed > 0 else "PARTIAL_UNVERIFIED"),
        "required_gates": len(results),
        "passed": sum(1 for r in results if r.status == GateStatus.PASSED),
        "failed": sum(1 for r in results if r.status == GateStatus.FAILED),
        "not_run": sum(1 for r in results if r.status == GateStatus.NOT_RUN),
        "inconclusive": sum(1 for r in results if r.status in {GateStatus.INCONCLUSIVE, GateStatus.INVALID_EVIDENCE, GateStatus.BLOCKED}),
        "bar_increment": BAR_INCREMENT,
        "gates": [r.to_dict() for r in results],
    }
