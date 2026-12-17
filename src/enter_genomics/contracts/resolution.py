"""ENTER-SIS 3.0 ResolutionEvidenceV1 contract and validator (ENTER-RESOLVE)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from enter_genomics.version import BAR_INCREMENT

ALLOWED_RESOLUTION_STATUSES = {
    "strict_refinement",
    "equivalent_resolution",
    "information_loss",
    "assumption_driven_refinement",
    "incomparable_models",
    "unresolved_refinement",
    "invalid_comparison",
    "not_assessed",
}


@dataclass(frozen=True)
class ResolutionEvidenceV1:
    """Shared cross-program result envelope for ENTER-RESOLVE (Section 13)."""

    evidence_id: str
    research_program_id: str
    evidence_origin: str
    method_identity: dict[str, Any]
    original_method_identity: dict[str, Any]
    execution: dict[str, Any]
    observation: dict[str, Any]
    identification: dict[str, Any]
    resolution: dict[str, Any]
    calibration: dict[str, Any]
    certification: dict[str, Any]
    governance: dict[str, Any]
    competing_explanations: tuple[str, ...] = ()
    selection_history: dict[str, Any] | None = None
    assumptions: tuple[str, ...] = ()
    outstanding_obligations: tuple[str, ...] = ()
    provenance: dict[str, Any] = field(default_factory=dict)
    schema_version: str = "1.0.0"

    def __post_init__(self) -> None:
        if not self.evidence_id.strip():
            raise ValueError("ResolutionEvidenceV1.evidence_id must be non-empty.")
        if not self.research_program_id.strip():
            raise ValueError("ResolutionEvidenceV1.research_program_id must be non-empty.")
        res_status = str(self.resolution.get("status", "not_assessed")).lower()
        if res_status not in ALLOWED_RESOLUTION_STATUSES:
            raise ValueError(f"Unsupported resolution status: {res_status!r}")
        if self.governance.get("bar_increment", BAR_INCREMENT) != 0:
            raise ValueError("BAR_INCREMENT must remain 0 (INV-001).")
        if self.governance.get("experimental", True) and self.governance.get("promotable", False):
            raise ValueError("Experimental ENTER-RESOLVE outputs cannot be promotable (RES-INV-023 / ADR-005).")
        if self.governance.get("causal_promotion", False) or self.governance.get("clinical_promotion", False):
            raise ValueError("Automatic causal or clinical promotion is prohibited (INV-007 / INV-008).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "evidence_id": self.evidence_id,
            "research_program_id": self.research_program_id,
            "evidence_origin": self.evidence_origin,
            "method_identity": self.method_identity,
            "original_method_identity": self.original_method_identity,
            "execution": self.execution,
            "observation": self.observation,
            "identification": self.identification,
            "resolution": self.resolution,
            "calibration": self.calibration,
            "certification": self.certification,
            "governance": self.governance,
            "competing_explanations": list(self.competing_explanations),
            "selection_history": self.selection_history,
            "assumptions": list(self.assumptions),
            "outstanding_obligations": list(self.outstanding_obligations),
            "provenance": self.provenance,
        }


def validate_resolution_evidence_dict(payload: dict[str, Any]) -> dict[str, Any]:
    """Fail-closed validation of a ResolutionEvidenceV1 JSON object (active under python -O)."""
    errors: list[str] = []
    required = [
        "schema_version", "evidence_id", "research_program_id", "evidence_origin",
        "method_identity", "execution", "observation", "identification",
        "resolution", "calibration", "certification", "governance",
    ]
    for key in required:
        if key not in payload:
            errors.append(f"Missing required field: {key}")

    gov = payload.get("governance", {})
    if isinstance(gov, dict):
        if gov.get("bar_increment") != 0:
            errors.append("governance.bar_increment must equal 0 (INV-001).")
        if gov.get("experimental", True) and gov.get("promotable", False):
            errors.append("Experimental evidence cannot set governance.promotable=true (RES-INV-023).")
        if gov.get("causal_promotion", False):
            errors.append("governance.causal_promotion must be false (INV-007).")
        if gov.get("clinical_promotion", False):
            errors.append("governance.clinical_promotion must be false (INV-008).")
    else:
        errors.append("governance must be a JSON object.")

    obs = payload.get("observation", {})
    if isinstance(obs, dict):
        if obs.get("missingness_preserved") is False:
            errors.append("observation.missingness_preserved cannot be false (INV-002 / RES-INV-006).")
        if obs.get("original_membership_preserved") is False:
            errors.append("observation.original_membership_preserved cannot be false (RES-INV-005).")

    ident = payload.get("identification", {})
    if isinstance(ident, dict):
        compat = ident.get("compatible_explanations", [])
        if len(compat) > 1 and ident.get("point_identified") is True:
            errors.append("Multiple compatible explanations cannot be marked point_identified=true (RES-INV-012).")

    res = payload.get("resolution", {})
    if isinstance(res, dict):
        st = str(res.get("status", "")).lower()
        if st not in ALLOWED_RESOLUTION_STATUSES:
            errors.append(f"Invalid resolution.status: {st!r}")
        if st in {"strict_refinement", "equivalent_resolution", "information_loss"} and not res.get("witness_ids"):
            errors.append(f"Definitive resolution status {st!r} requires non-empty witness_ids.")

    cert = payload.get("certification", {})
    if isinstance(cert, dict):
        if cert.get("certified_claims") and not payload.get("execution", {}).get("witnesses"):
            errors.append("Certified claims require execution witnesses (RES-B017 / INV-010).")

    return {"valid": len(errors) == 0, "errors": errors, "evidence_id": payload.get("evidence_id")}
