"""MR-410: Genuine numerical replay separating checksum verification from study recomputation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from enter_mr.contracts.manifest import StudyManifest, StudyMode
from enter_mr.reporting.bundle import verify_study_bundle


class ReplayStatus(str, Enum):
    INTEGRITY_VERIFIED = "INTEGRITY_VERIFIED"
    PROVENANCE_LOADED = "PROVENANCE_LOADED"
    REPLAY_EXECUTED = "REPLAY_EXECUTED"
    NUMERICALLY_REPRODUCED = "NUMERICALLY_REPRODUCED"
    REPLAY_BLOCKED = "REPLAY_BLOCKED"
    REPRODUCTION_FAILED = "REPRODUCTION_FAILED"


@dataclass(frozen=True)
class ReplayReport:
    status: ReplayStatus
    study_id: str
    mode: str
    max_abs_diff: float | None
    compared_methods: tuple[str, ...]
    errors: tuple[str, ...] = ()
    identification: str = ""

    @property
    def replayed(self) -> bool:
        return self.status in (ReplayStatus.NUMERICALLY_REPRODUCED, ReplayStatus.REPLAY_EXECUTED)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "replayed": self.replayed,
            "study_id": self.study_id,
            "mode": self.mode,
            "max_abs_diff": self.max_abs_diff,
            "compared_methods": list(self.compared_methods),
            "identification": self.identification,
            "errors": list(self.errors),
            "note": "Computational replay verifies reproducibility on the same data, not independent empirical replication.",
        }


def replay_study_bundle(
    bundle_dir: str | Path,
    *,
    mode: str = "numerical",
    tol: float = 1e-10,
    manifest_dir: str | Path | None = None,
) -> ReplayReport:
    """Verify bundle integrity, then recompute the frozen study and compare numerical results (MR-410)."""
    target = Path(bundle_dir)
    ok, errors = verify_study_bundle(target)
    if not ok:
        return ReplayReport(
            status=ReplayStatus.REPRODUCTION_FAILED,
            study_id="",
            mode=mode,
            max_abs_diff=None,
            compared_methods=(),
            errors=tuple(errors),
        )

    manifest_raw = json.loads((target / "manifest.frozen.json").read_text(encoding="utf-8"))
    stored_results = json.loads((target / "estimator_results.json").read_text(encoding="utf-8"))
    stored_ident = json.loads((target / "identification.json").read_text(encoding="utf-8"))
    manifest = StudyManifest.from_dict(manifest_raw)

    if mode == "provenance":
        return ReplayReport(
            status=ReplayStatus.PROVENANCE_LOADED,
            study_id=manifest.study_id,
            mode=mode,
            max_abs_diff=None,
            compared_methods=(),
            identification=str(stored_ident.get("status", "")),
        )

    # Genuine numerical recomputation
    from enter_mr.study import MRStudy

    try:
        study = MRStudy(manifest, manifest_dir=manifest_dir)
        study.validate_inputs()
        study.select_instruments()
        study.harmonize()
        study.audit_identification()
        recomputed = study.estimate()
        if mode == "full":
            study.run_sensitivity()
    except (FileNotFoundError, ValueError) as exc:
        return ReplayReport(
            status=ReplayStatus.REPLAY_BLOCKED,
            study_id=manifest.study_id,
            mode=mode,
            max_abs_diff=None,
            compared_methods=(),
            errors=(str(exc),),
            identification=str(stored_ident.get("status", "")),
        )

    diffs: list[float] = []
    compared: list[str] = []
    mismatches: list[str] = []
    for method_id, stored_rec in stored_results.items():
        if method_id not in recomputed:
            mismatches.append(f"Method {method_id!r} present in bundle but absent on replay.")
            continue
        rec_new = recomputed[method_id].to_dict()
        compared.append(method_id)
        eff_old = stored_rec.get("effect", {})
        eff_new = rec_new.get("effect", {})
        if eff_old.get("status") != eff_new.get("status"):
            mismatches.append(
                f"Method {method_id!r} effect status mismatch: {eff_old.get('status')} vs {eff_new.get('status')}"
            )
        elif eff_old.get("status") == "OBSERVED":
            d = abs(float(eff_old["value"]) - float(eff_new["value"]))
            diffs.append(d)
            if d > tol:
                mismatches.append(f"Method {method_id!r} effect diff {d:.3e} exceeds tolerance {tol:.3e}")

    max_diff = max(diffs) if diffs else 0.0
    if mismatches:
        return ReplayReport(
            status=ReplayStatus.REPRODUCTION_FAILED,
            study_id=manifest.study_id,
            mode=mode,
            max_abs_diff=max_diff,
            compared_methods=tuple(compared),
            errors=tuple(mismatches),
            identification=str(stored_ident.get("status", "")),
        )

    return ReplayReport(
        status=ReplayStatus.NUMERICALLY_REPRODUCED,
        study_id=manifest.study_id,
        mode=mode,
        max_abs_diff=max_diff,
        compared_methods=tuple(compared),
        identification=str(stored_ident.get("status", "")),
    )
