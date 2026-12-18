"""ATLAS-R5 cross-program AtlasEvidenceV1 contract and fail-closed validator."""

from __future__ import annotations

from typing import Any

PROHIBITED_PROMOTION_CLAIMS: frozenset[str] = frozenset({
    "BOUNDARY_BLEED_ELIMINATED",
    "ANATOMICAL_LOCATION_CERTIFIED",
    "CAUSAL_CELL_IDENTIFIED",
    "TRAIT_A_CERTIFIED",
    "TRAIT_B_CERTIFIED",
    "CLINICAL_DISEASE_ATTRIBUTION",
})

VALID_ATLAS_PROGRAMS: frozenset[str] = frozenset({
    "ATLAS-R1", "ATLAS-R2", "ATLAS-R3", "ATLAS-R4", "ATLAS-R5", "ATLAS-R6",
})


def validate_atlas_evidence_dict(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate an AtlasEvidenceV1 artifact against ENTER-ATLAS governance invariants.

    Runs with explicit conditional checks (no bare assert) so guards survive python -O.
    """
    errors: list[str] = []
    if not isinstance(payload, dict):
        return {"ok": False, "errors": ["Artifact payload must be a JSON object."]}

    for req in ("schema_version", "evidence_id", "research_program_id", "data_origin", "method", "governance"):
        if req not in payload:
            errors.append(f"Missing required top-level field: {req}")

    prog = str(payload.get("research_program_id", ""))
    if prog and prog not in VALID_ATLAS_PROGRAMS:
        errors.append(f"Unknown ENTER-ATLAS research_program_id: {prog}")

    gov = payload.get("governance", {})
    if isinstance(gov, dict):
        if gov.get("bar_increment") != 0:
            errors.append("Standing invariant violated: governance.bar_increment must be 0.")
        if gov.get("experimental") is True and gov.get("promotable") is True:
            errors.append("ADR-005 / ATLAS-INV-029 violated: experimental evidence cannot be promotable.")
        if gov.get("causal_promotion") is True:
            errors.append("ATLAS-INV-030 violated: automatic causal_promotion is prohibited.")
        if gov.get("clinical_promotion") is True:
            errors.append("ATLAS-INV-018 / ATLAS-INV-030 violated: clinical_promotion is prohibited.")
    else:
        errors.append("governance must be a JSON object.")

    obs = payload.get("observation", {})
    if isinstance(obs, dict):
        if obs.get("missingness_preserved") is False:
            errors.append("ATLAS-INV-001 violated: missingness_preserved cannot be false.")

    cal = payload.get("calibration", {})
    if isinstance(cal, dict):
        if cal.get("marginal") == "CALIBRATED" and cal.get("joint") == "INFERRED_FROM_MARGINAL":
            errors.append("ATLAS-INV-015 violated: joint calibration cannot be inferred from marginal calibration.")

    claims = payload.get("claims", [])
    if isinstance(claims, list):
        for c in claims:
            if str(c).upper() in PROHIBITED_PROMOTION_CLAIMS:
                errors.append(f"ATLAS-INV-030 violated: prohibited claim {c!r} present.")

    witnesses = payload.get("execution_witnesses")
    if witnesses is not None and not isinstance(witnesses, (list, dict)):
        errors.append("execution_witnesses must be a list or object when supplied.")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "research_program_id": prog,
        "data_origin": payload.get("data_origin", "unknown"),
        "bar_increment": gov.get("bar_increment") if isinstance(gov, dict) else None,
    }
