"""Consolidated Study 103E integration benchmark and Scientific Difference Classifier (EG-027)."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.registry import find_repo_root


class DifferenceCategory(str, Enum):
    INPUT_CHANGE = "INPUT_CHANGE"
    VARIANT_UNIVERSE_CHANGE = "VARIANT_UNIVERSE_CHANGE"
    ALLELE_ALIGNMENT_CHANGE = "ALLELE_ALIGNMENT_CHANGE"
    LD_REFERENCE_CHANGE = "LD_REFERENCE_CHANGE"
    MEASUREMENT_SCALE_CHANGE = "MEASUREMENT_SCALE_CHANGE"
    SAMPLE_OVERLAP_CHANGE = "SAMPLE_OVERLAP_CHANGE"
    HYPOTHESIS_FAMILY_CHANGE = "HYPOTHESIS_FAMILY_CHANGE"
    METHOD_CHANGE = "METHOD_CHANGE"
    NUMERICAL_PRECISION_CHANGE = "NUMERICAL_PRECISION_CHANGE"
    MISSINGNESS_CHANGE = "MISSINGNESS_CHANGE"
    IDENTIFICATION_CHANGE = "IDENTIFICATION_CHANGE"
    EVIDENCE_POLICY_CHANGE = "EVIDENCE_POLICY_CHANGE"
    REPORTING_ONLY_CHANGE = "REPORTING_ONLY_CHANGE"
    INTENTIONAL_BUG_FIX = "INTENTIONAL_BUG_FIX"
    UNEXPLAINED_REGRESSION = "UNEXPLAINED_REGRESSION"


def locate_103e_assets(repo_root: Path | None = None) -> dict[str, Any]:
    root = repo_root or find_repo_root()
    candidates = {
        "magma_103e": root / "packages" / "enter-magma" / "benchmarks" / "studies" / "103e",
        "cgr_103e": root / "packages" / "cgr-enter" / "reproduce" / "enter_103e",
        "platform_103e": root / "benchmarks" / "studies" / "103e",
    }
    return {k: {"path": str(p), "exists": p.exists()} for k, p in candidates.items()}


def classify_difference(baseline_val: Any, candidate_val: Any, *, declared_reason: DifferenceCategory | None = None) -> dict[str, Any]:
    if baseline_val == candidate_val:
        return {"changed": False, "category": None, "accepted": True}
    cat = declared_reason or DifferenceCategory.UNEXPLAINED_REGRESSION
    return {
        "changed": True,
        "category": cat.value,
        "accepted": cat != DifferenceCategory.UNEXPLAINED_REGRESSION,
    }
