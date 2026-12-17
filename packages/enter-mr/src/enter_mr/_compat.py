"""Optional ENTER ecosystem compatibility, sibling probing, and operation-level witnesses (MR-401, MR-412, MR-414)."""

from __future__ import annotations

import importlib
import importlib.metadata
from enum import Enum
from typing import Any

from enter_mr.contracts.results import ExecutionWitness, WitnessExecutionStatus


class SiblingParticipationStatus(str, Enum):
    """MR-401: Independent installation vs interface vs study-execution states."""

    NOT_INSTALLED = "NOT_INSTALLED"
    INSTALLED_INCOMPATIBLE = "INSTALLED_INCOMPATIBLE"
    INSTALLED_UNWIRED = "INSTALLED_UNWIRED"
    INTERFACE_RESOLVED = "INTERFACE_RESOLVED"
    PROBE_EXECUTED = "PROBE_EXECUTED"
    STUDY_EXECUTED = "STUDY_EXECUTED"
    OUTPUT_VALIDATED = "OUTPUT_VALIDATED"


CANDIDATE_SIBLING_FLOORS: dict[str, str] = {
    "enter-core": "2.1.0",
    "enter-ldsc": "3.0.0",
    "enter-coloc": "3.1.0",
    "enter-twas": "3.1.0",
    "enter-magma": "1.0.0",
    "cgr-enter": "8.1.0",
}

_MODULE_MAP: dict[str, str] = {
    "enter-core": "enter_core",
    "enter-ldsc": "enter_ldsc",
    "enter-coloc": "enter_coloc",
    "enter-twas": "enter_twas",
    "enter-magma": "enter_magma",
    "cgr-enter": "cgr_enter",
}

EXTRA_STATUS_REGISTRY: dict[str, dict[str, str]] = {
    "core": {"status": "OPTIONAL", "note": "Live enter-core delegation when installed."},
    "stack": {"status": "OPTIONAL", "note": "Full seven-repository ENTER stack integration."},
    "yaml": {"status": "OPTIONAL", "note": "Full YAML 1.1 manifest parsing via PyYAML; canonical JSON requires no extra."},
    "dev": {"status": "OPTIONAL", "note": "Development testing tools (pytest)."},
    "reference": {"status": "EXTERNAL_RUNTIME_REQUIRED", "note": "External R reference backends (MR-cML, CAUSE, MR-APSS, MRAID, MRBEE) managed outside pip."},
    "bayes": {"status": "RESERVED", "note": "Reserved for v2.0 reference-calibrated Bayesian extensions."},
    "longitudinal": {"status": "RESERVED", "note": "Reserved for v2.0 longitudinal trajectory extensions."},
}


def _parse_version_tuple(ver: str) -> tuple[int, ...]:
    parts: list[int] = []
    for token in ver.split("."):
        digits = "".join(ch for ch in token if ch.isdigit())
        if digits:
            parts.append(int(digits))
        else:
            break
    return tuple(parts) if parts else (0,)


def inspect_sibling_ecosystem(*, probe: bool = False) -> dict[str, dict[str, Any]]:
    """Inspect installed sibling packages and optionally execute interface probes without claiming study participation."""
    report: dict[str, dict[str, Any]] = {}
    for dist_name, floor in CANDIDATE_SIBLING_FLOORS.items():
        mod_name = _MODULE_MAP[dist_name]
        try:
            ver = importlib.metadata.version(dist_name)
            mod = importlib.import_module(mod_name)
            installed = True
            compatible = _parse_version_tuple(ver) >= _parse_version_tuple(floor)
            if not compatible:
                p_status = SiblingParticipationStatus.INSTALLED_INCOMPATIBLE
                w_status = WitnessExecutionStatus.INSTALLED
            elif probe:
                has_ver = hasattr(mod, "__version__") or hasattr(mod, "__file__")
                p_status = (
                    SiblingParticipationStatus.PROBE_EXECUTED
                    if has_ver
                    else SiblingParticipationStatus.INTERFACE_RESOLVED
                )
                w_status = WitnessExecutionStatus.VERSION_COMPATIBLE
            else:
                p_status = SiblingParticipationStatus.INSTALLED_UNWIRED
                w_status = WitnessExecutionStatus.VERSION_COMPATIBLE
        except (importlib.metadata.PackageNotFoundError, ImportError):
            ver = None
            installed = False
            compatible = False
            p_status = SiblingParticipationStatus.NOT_INSTALLED
            w_status = WitnessExecutionStatus.UNAVAILABLE

        report[dist_name] = {
            "installed": installed,
            "version": ver,
            "candidate_floor": floor,
            "floor_satisfied": compatible,
            "status": w_status.value,
            "participation_status": p_status.value,
            "participated_in_analysis": False,
        }
    return report


def make_witness(
    operation: str,
    requested_backend: str,
    resolved_backend: str,
    status: WitnessExecutionStatus,
    input_digest: str,
    output_digest: str,
    *,
    fallback_used: bool = False,
    reference_validation: str = "NOT_RUN",
) -> ExecutionWitness:
    return ExecutionWitness(
        operation=operation,
        requested_backend=requested_backend,
        resolved_backend=resolved_backend,
        execution_status=status,
        fallback_used=fallback_used,
        input_digest=input_digest,
        output_digest=output_digest,
        reference_validation=reference_validation,
    )
