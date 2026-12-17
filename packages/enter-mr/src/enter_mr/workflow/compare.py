"""MR-474: Structured scientific study bundle comparison with full delta taxonomy."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any


class DeltaKind(str, Enum):
    INPUT_CHANGE = "INPUT_CHANGE"
    COHORT_CHANGE = "COHORT_CHANGE"
    SELECTION_CHANGE = "SELECTION_CHANGE"
    ALLELE_ORIENTATION_CHANGE = "ALLELE_ORIENTATION_CHANGE"
    LD_REFERENCE_CHANGE = "LD_REFERENCE_CHANGE"
    OVERLAP_MODEL_CHANGE = "OVERLAP_MODEL_CHANGE"
    ESTIMAND_CHANGE = "ESTIMAND_CHANGE"
    COVARIANCE_CHANGE = "COVARIANCE_CHANGE"
    METHOD_CHANGE = "METHOD_CHANGE"
    BACKEND_CHANGE = "BACKEND_CHANGE"
    NUMERICAL_CHANGE = "NUMERICAL_CHANGE"
    IDENTIFICATION_CHANGE = "IDENTIFICATION_CHANGE"
    CONFIDENCE_SET_CHANGE = "CONFIDENCE_SET_CHANGE"
    ASSUMPTION_CHANGE = "ASSUMPTION_CHANGE"
    CALIBRATION_CHANGE = "CALIBRATION_CHANGE"
    OBLIGATION_CHANGE = "OBLIGATION_CHANGE"
    REPORT_ONLY_CHANGE = "REPORT_ONLY_CHANGE"
    UNATTRIBUTED_CHANGE = "UNATTRIBUTED_CHANGE"


@dataclass(frozen=True)
class StudyComparisonReport:
    baseline_dir: str
    candidate_dir: str
    deltas: tuple[str, ...]
    details: dict[str, Any]
    independent_evidence_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "baseline_dir": self.baseline_dir,
            "candidate_dir": self.candidate_dir,
            "deltas": list(self.deltas),
            "details": self.details,
            "independent_evidence_increment": self.independent_evidence_increment,
        }


def _load_json(bundle_dir: Path, name: str) -> Any:
    p = bundle_dir / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def compare_study_bundles(baseline_dir: str | Path, candidate_dir: str | Path) -> StudyComparisonReport:
    """Compare two ENTER-MR study bundles scientifically beyond raw checksum equality (MR-474)."""
    bdir = Path(baseline_dir)
    cdir = Path(candidate_dir)
    deltas: list[str] = []
    details: dict[str, Any] = {}

    if _load_json(bdir, "input_certificates.json") != _load_json(cdir, "input_certificates.json"):
        deltas.append(DeltaKind.INPUT_CHANGE.value)
    if _load_json(bdir, "estimands.json") != _load_json(cdir, "estimands.json"):
        deltas.append(DeltaKind.ESTIMAND_CHANGE.value)
    if _load_json(bdir, "selection_history.json") != _load_json(cdir, "selection_history.json"):
        deltas.append(DeltaKind.SELECTION_CHANGE.value)
    if _load_json(bdir, "sample_overlap.json") != _load_json(cdir, "sample_overlap.json"):
        deltas.append(DeltaKind.OVERLAP_MODEL_CHANGE.value)
    if _load_json(bdir, "covariance.json") != _load_json(cdir, "covariance.json"):
        deltas.append(DeltaKind.COVARIANCE_CHANGE.value)

    b_id = _load_json(bdir, "identification.json")
    c_id = _load_json(cdir, "identification.json")
    if b_id.get("status") != c_id.get("status"):
        deltas.append(DeltaKind.IDENTIFICATION_CHANGE.value)
        details["identification_status"] = f"{b_id.get('status')} -> {c_id.get('status')}"

    b_est = _load_json(bdir, "estimator_results.json")
    c_est = _load_json(cdir, "estimator_results.json")
    if set(b_est.keys()) != set(c_est.keys()):
        deltas.append(DeltaKind.METHOD_CHANGE.value)
    elif b_est != c_est:
        deltas.append(DeltaKind.NUMERICAL_CHANGE.value)

    if _load_json(bdir, "confidence_sets.json") != _load_json(cdir, "confidence_sets.json"):
        deltas.append(DeltaKind.CONFIDENCE_SET_CHANGE.value)
    if _load_json(bdir, "assumptions.json") != _load_json(cdir, "assumptions.json"):
        deltas.append(DeltaKind.ASSUMPTION_CHANGE.value)
    if _load_json(bdir, "unresolved_obligations.json") != _load_json(cdir, "unresolved_obligations.json"):
        deltas.append(DeltaKind.OBLIGATION_CHANGE.value)

    b_html = (bdir / "report.html").read_text(encoding="utf-8") if (bdir / "report.html").exists() else ""
    c_html = (cdir / "report.html").read_text(encoding="utf-8") if (cdir / "report.html").exists() else ""
    if not deltas and b_html != c_html:
        deltas.append(DeltaKind.REPORT_ONLY_CHANGE.value)

    details["baseline_methods"] = sorted(b_est.keys())
    details["candidate_methods"] = sorted(c_est.keys())
    return StudyComparisonReport(
        baseline_dir=str(bdir),
        candidate_dir=str(cdir),
        deltas=tuple(deltas),
        details=details,
        independent_evidence_increment=0,
    )
