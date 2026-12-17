"""Optional ENTER-Genomics ENTER-SIS 3.0 compatibility adapter."""

from __future__ import annotations

import importlib
from typing import Any

from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.contracts.missingness import MissingnessState, MissingWitness
from enter_fmap.exceptions import UnsupportedCapabilityError


def probe_enter_genomics() -> dict[str, Any]:
    try:
        mod = importlib.import_module("enter_genomics")
        return {
            "available": True,
            "version": getattr(mod, "__version__", "unknown"),
            "enter_sis_version": getattr(mod, "ENTER_SIS_VERSION", "unknown"),
        }
    except ImportError:
        return {"available": False, "version": None, "enter_sis_version": None}


def to_enter_genomics_missing_witness(
    witness: MissingWitness,
    *,
    operation_id: str = "enter_fmap.missingness_adapter",
    stage: str = "L2_inputs",
) -> Any:
    """Convert an ENTER-FMAP MissingWitness into an enter_genomics.contracts.MissingWitness."""
    try:
        from enter_genomics.contracts.missingness import (
            MissingReason as EgMissingReason,
            MissingWitness as EgMissingWitness,
        )
    except ImportError as exc:
        raise UnsupportedCapabilityError("enter-genomics is not installed.") from exc

    mapping = {
        MissingnessState.NOT_MEASURED: EgMissingReason.INPUT_MISSING,
        MissingnessState.NOT_AVAILABLE: EgMissingReason.SOURCE_UNAVAILABLE,
        MissingnessState.NOT_APPLICABLE: EgMissingReason.NOT_REQUESTED,
        MissingnessState.FILTERED: EgMissingReason.INSUFFICIENT_COVERAGE,
        MissingnessState.FAILED_VALIDATION: EgMissingReason.UNSUPPORTED_INPUT,
        MissingnessState.BELOW_REPORTING_LIMIT: EgMissingReason.INSUFFICIENT_INFORMATION,
        MissingnessState.STRUCTURALLY_MISSING: EgMissingReason.NOT_REQUESTED,
        MissingnessState.UNKNOWN: EgMissingReason.INSUFFICIENT_INFORMATION,
    }
    if not witness.is_missing:
        raise UnsupportedCapabilityError(
            f"Observed witness {witness.field_name!r} (state={witness.state.value}) is not a missingness record."
        )
    return EgMissingWitness(
        reason=mapping.get(witness.state, EgMissingReason.INSUFFICIENT_INFORMATION),
        source_engine="enter-fmap",
        operation_id=operation_id,
        stage=stage,
        detail=witness.reason or f"enter_fmap:{witness.state.value}:{witness.field_name}",
    )


def bundle_to_domain_envelope(bundle: EvidenceBundle) -> Any:
    """Export an EvidenceBundle to an enter_genomics.contracts.DomainEvidenceEnvelope."""
    try:
        from enter_genomics.contracts.exchanges import DomainEvidenceEnvelope
    except ImportError as exc:
        raise UnsupportedCapabilityError("enter-genomics is not installed.") from exc

    return DomainEvidenceEnvelope(
        engine="enter-fmap",
        entity_id=bundle.result_id,
        source_datasets=tuple(bundle.provenance.evidence_sources) or (bundle.evidence_origin.value,),
        payload={
            "method_id": bundle.method.id,
            "identification_status": bundle.identification.status.value,
            "numerical_status": bundle.numerical_assessment.status,
            "calibration_status": bundle.calibration.status.value,
            "certification_decision": bundle.certification_decision.value,
            "promotable": bundle.governance.promotable,
            "bar_increment": bundle.governance.bar_increment,
            "limitations": list(bundle.identification.limitations) + list(bundle.numerical_assessment.limitations),
        },
        experimental=bundle.governance.experimental,
    )
