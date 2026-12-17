"""Platform-wide evidence-backed Release Gates A-P (BUG-009 / EG-026)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.results import ImplementationAvailability
from enter_genomics.governance.linter import lint_ast_tree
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
    evidence_artifacts: tuple[str, ...] = field(default_factory=tuple)
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "name": self.name,
            "status": self.status.value,
            "evidence": self.evidence,
            "executed": self.executed,
            "evidence_artifacts": list(self.evidence_artifacts),
            "reason": self.reason or self.evidence,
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


def collect_gate_evidence(
    *,
    repo_root: Path | None = None,
    bundle_dir: str | Path | None = None,
    evidence_file: str | Path | None = None,
    run_ast_lint: bool = False,
) -> dict[str, dict[str, Any]]:
    """Collect real executed gate evidence from optional JSON artifacts, verified bundles, and AST lint."""
    artifacts: dict[str, dict[str, Any]] = {}

    if evidence_file is not None:
        raw = json.loads(Path(evidence_file).read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            for gid, val in raw.items():
                if isinstance(val, dict):
                    artifacts[str(gid)] = dict(val)

    if run_ast_lint:
        root = repo_root or find_repo_root()
        src_dir = root / "src"
        if src_dir.is_dir():
            lint_res = lint_ast_tree(src_dir)
            artifacts.setdefault("E", {
                "status": GateStatus.PASSED.value if lint_res["ok"] else GateStatus.FAILED.value,
                "executed": True,
                "evidence": f"AST invariant lint on src/: {len(lint_res['violations'])} violation(s)",
                "evidence_artifacts": [str(src_dir)],
            })

    if bundle_dir is not None:
        from enter_genomics.workflow.engine import verify_bundle

        bdir = Path(bundle_dir)
        ver = verify_bundle(bdir)
        artifacts["N"] = {
            "status": GateStatus.PASSED.value if ver["ok"] else GateStatus.FAILED.value,
            "executed": True,
            "evidence": f"Bundle verification status={ver['status']} ({ver['reproducibility_level']}, {ver['verified_files']} files)",
            "evidence_artifacts": [str(bdir / "checksums.sha256"), str(bdir / "bundle_manifest.json")],
        }
        comp_html = bdir / "reporting" / "companion.html"
        comp_ok = ver["ok"] and comp_html.is_file() and "BAR_INCREMENT = 0" in comp_html.read_text(encoding="utf-8")
        artifacts["O"] = {
            "status": GateStatus.PASSED.value if comp_ok else GateStatus.FAILED.value,
            "executed": True,
            "evidence": f"Offline Scientific Companion verified={comp_ok} ({comp_html.name})",
            "evidence_artifacts": [str(comp_html)],
        }

    return artifacts


def evaluate_platform_gates(
    *,
    profile: str = "integrated",
    repo_root: Path | None = None,
    evidence_artifacts: dict[str, dict[str, Any]] | None = None,
    include_all: bool = True,
) -> dict[str, Any]:
    """Evaluate Gates A-P honestly from real checks and supplied executed evidence artifacts.

    An unexecuted gate (executed=False) or missing evidence artifact can never pass release Gate P.
    """
    root = repo_root or find_repo_root()
    artifacts = evidence_artifacts or {}
    caps = discover_capabilities()
    reg = verify_registries(root)
    results: list[PlatformGateResult] = []

    # Gate A: Migration baseline manifests present and parseable for all 7 packages
    manifests_dir = root / "migration" / "baseline" / "source_manifests"
    expected_pkgs = ["enter-core", "enter-ldsc", "enter-magma", "enter-twas", "enter-coloc", "enter-mr", "cgr-enter"]
    valid_manifests: list[str] = []
    for p in expected_pkgs:
        mp = manifests_dir / f"{p}.json"
        if mp.is_file():
            try:
                data = json.loads(mp.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data:
                    valid_manifests.append(str(mp))
            except Exception:
                pass
    results.append(
        PlatformGateResult(
            "A",
            "Repository migration",
            GateStatus.PASSED if len(valid_manifests) == 7 else GateStatus.FAILED,
            f"{len(valid_manifests)}/7 source manifests verified in migration/baseline/source_manifests/",
            executed=True,
            evidence_artifacts=tuple(valid_manifests),
        )
    )

    # Gate B: Root pyproject + all 7 member package pyprojects present
    found_pkgs = [str(root / "packages" / p / "pyproject.toml") for p in expected_pkgs if (root / "packages" / p / "pyproject.toml").is_file()]
    has_root_pyproj = (root / "pyproject.toml").is_file()
    results.append(
        PlatformGateResult(
            "B",
            "Packaging",
            GateStatus.PASSED if (has_root_pyproj and len(found_pkgs) == 7) else GateStatus.FAILED,
            f"root pyproject={has_root_pyproj}, member packages={len(found_pkgs)}/7",
            executed=True,
            evidence_artifacts=tuple(([str(root / "pyproject.toml")] if has_root_pyproj else []) + found_pkgs),
        )
    )

    # Gate C: Legacy namespace imports
    avail = [k for k, v in caps.items() if v.availability == ImplementationAvailability.AVAILABLE]
    results.append(
        PlatformGateResult(
            "C",
            "Backward compatibility",
            GateStatus.PASSED if len(avail) == 7 else GateStatus.INCONCLUSIVE,
            f"{len(avail)}/7 legacy namespaces importable ({', '.join(avail)})",
            executed=True,
            evidence_artifacts=tuple(avail),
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
            evidence_artifacts=tuple(reg["present"]),
        )
    )

    # Evidence-backed gates D, E, F, H, I, J, K, L, M, N, O
    if include_all:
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
                        "No verified execution evidence available.",
                        executed=False,
                        evidence_artifacts=(),
                        reason="No verified execution evidence available.",
                    )
                )
            else:
                executed_flag = bool(art.get("executed", False))
                raw_status = str(art.get("status", "INVALID_EVIDENCE"))
                try:
                    st = GateStatus(raw_status)
                except ValueError:
                    st = GateStatus.INVALID_EVIDENCE
                # BUG-009: An unexecuted gate can NEVER be marked PASSED
                if st == GateStatus.PASSED and not executed_flag:
                    st = GateStatus.INVALID_EVIDENCE
                ev_list = tuple(str(x) for x in art.get("evidence_artifacts", ()))
                if st == GateStatus.PASSED and not ev_list:
                    st = GateStatus.INVALID_EVIDENCE
                results.append(
                    PlatformGateResult(
                        gid,
                        gname,
                        st,
                        str(art.get("evidence", "Evidence artifact recorded")),
                        executed=executed_flag,
                        evidence_artifacts=ev_list,
                        reason=str(art.get("reason", art.get("evidence", ""))),
                    )
                )

    # Sort A..O
    order = {gid: i for i, (gid, _) in enumerate(GATE_SPECIFICATIONS)}
    results.sort(key=lambda r: order[r.gate_id])

    upstream_expected = 15 if include_all else len(results)
    passed_exec = sum(1 for r in results if r.status == GateStatus.PASSED and r.executed)
    failed = sum(1 for r in results if r.status == GateStatus.FAILED)
    not_run = sum(1 for r in results if r.status == GateStatus.NOT_RUN)
    inconclusive = sum(
        1 for r in results
        if r.status in {GateStatus.INCONCLUSIVE, GateStatus.INVALID_EVIDENCE, GateStatus.BLOCKED}
    )

    # Gate P: Release readiness — passes ONLY when ALL 15 upstream gates are both executed AND passed
    if not include_all or len(results) < 15:
        p_status = GateStatus.INCONCLUSIVE
        p_ev = f"Only {len(results)}/15 upstream gates evaluated; full Gate A-O evaluation required."
    elif failed > 0:
        p_status = GateStatus.FAILED
        p_ev = f"{failed} upstream gate(s) failed."
    elif not_run > 0 or inconclusive > 0 or passed_exec < upstream_expected:
        p_status = GateStatus.INCONCLUSIVE
        p_ev = f"{not_run} gate(s) NOT_RUN, {inconclusive} inconclusive/invalid ({passed_exec}/15 executed+passed)."
    else:
        p_status = GateStatus.PASSED
        p_ev = "All 15 upstream platform gates executed and passed with supporting evidence artifacts."

    results.append(
        PlatformGateResult(
            "P",
            "Release readiness",
            p_status,
            p_ev,
            executed=True,
            evidence_artifacts=tuple(r.gate_id for r in results if r.status == GateStatus.PASSED and r.executed),
        )
    )

    return {
        "profile": profile,
        "include_all": include_all,
        "release_ready": p_status == GateStatus.PASSED,
        "status": "READY" if p_status == GateStatus.PASSED else ("FAILED" if failed > 0 else "PARTIAL_UNVERIFIED"),
        "required_gates": len(results),
        "passed": sum(1 for r in results if r.status == GateStatus.PASSED),
        "failed": sum(1 for r in results if r.status == GateStatus.FAILED),
        "not_run": sum(1 for r in results if r.status == GateStatus.NOT_RUN),
        "inconclusive": sum(
            1 for r in results
            if r.status in {GateStatus.INCONCLUSIVE, GateStatus.INVALID_EVIDENCE, GateStatus.BLOCKED}
        ),
        "bar_increment": BAR_INCREMENT,
        "gates": [r.to_dict() for r in results],
    }
