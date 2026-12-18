"""ENTER-ATLAS artifact auditing, comparison, and verification handlers (CLI-backed, python -O safe)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from enter_genomics.contracts.atlas.annotations import AnnotationSupportVsMass
from enter_genomics.contracts.atlas.evidence import validate_atlas_evidence_dict
from enter_genomics.contracts.atlas.measurements import AtlasIndependenceAssessment
from enter_genomics.contracts.atlas.observations import ObservationAvailability, ObservationRecord
from enter_genomics.research_registry import load_atlas_capabilities


def _load_json_target(target: str | Path) -> dict[str, Any]:
    p = Path(target)
    if p.is_dir():
        for cand in ("evidence.json", "manifest.json", "summary.json"):
            if (p / cand).exists():
                p = p / cand
                break
    if not p.exists():
        raise FileNotFoundError(f"ENTER-ATLAS target not found: {target}")
    return json.loads(p.read_text(encoding="utf-8"))


def inspect_atlas_target(target: str | None = None) -> dict[str, Any]:
    if not target:
        return {"initiative": "ENTER-ATLAS", "programs": load_atlas_capabilities(), "bar_increment": 0}
    data = _load_json_target(target)
    return {
        "evidence_id": data.get("evidence_id"),
        "research_program_id": data.get("research_program_id"),
        "data_origin": data.get("data_origin"),
        "method": data.get("method"),
        "governance": data.get("governance"),
    }


def validate_atlas_target(target: str) -> dict[str, Any]:
    return validate_atlas_evidence_dict(_load_json_target(target))


def audit_observations(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    records_raw = data.get("observations", [])
    valid = 0
    errors: list[str] = []
    counts: dict[str, int] = {}
    for item in records_raw:
        try:
            rec = ObservationRecord(
                observation_id=str(item["observation_id"]),
                availability=ObservationAvailability(str(item["availability"])),
                value=item.get("value"),
                source_id=str(item.get("source_id", data.get("evidence_id", "UNKNOWN"))),
                reason=item.get("reason"),
            )
            valid += 1
            counts[rec.availability.value] = counts.get(rec.availability.value, 0) + 1
        except (KeyError, ValueError) as exc:
            errors.append(str(exc))
    return {"ok": len(errors) == 0, "valid_count": valid, "availability_counts": counts, "errors": errors, "bar_increment": 0}


def audit_geometry(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    geom = data.get("geometry", {})
    frame = geom.get("coordinate_frame")
    ok = bool(frame) and frame != "MISSING"
    return {
        "ok": ok,
        "coordinate_frame": frame,
        "boundary_provenance": geom.get("boundary_provenance", "UNKNOWN"),
        "directional_sensitivity": geom.get("directional_sensitivity", "NOT_ASSESSED"),
        "registration_status": geom.get("registration_status", "COORDINATES_AVAILABLE"),
        "bar_increment": 0,
    }


def audit_boundaries(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    geom = data.get("geometry", {})
    return {
        "ok": True,
        "boundary_provenance": geom.get("boundary_provenance", "UNKNOWN"),
        "indirect_mixing_assessed": bool(geom.get("indirect_mixing_assessed", False)),
        "bar_increment": 0,
    }


def audit_registration(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    geom = data.get("geometry", {})
    return {
        "ok": True,
        "registration_status": geom.get("registration_status", "COORDINATES_AVAILABLE"),
        "foliation_invariance_claimed": False,
        "bar_increment": 0,
    }


def audit_coverage(target: str) -> dict[str, Any]:
    obs = audit_observations(target)
    counts = obs["availability_counts"]
    return {
        "ok": obs["ok"],
        "n_observed_zero": counts.get("OBSERVED_ZERO", 0),
        "n_observed_positive": counts.get("OBSERVED_POSITIVE", 0),
        "n_unavailable": sum(v for k, v in counts.items() if k not in ("OBSERVED_ZERO", "OBSERVED_POSITIVE", "OBSERVED_VALUE", "MODEL_DERIVED")),
        "errors": obs["errors"],
        "bar_increment": 0,
    }


def audit_dependence(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    dep = data.get("dependence", {})
    cal = data.get("calibration", {})
    return {
        "ok": True,
        "spatial_dependence": dep.get("spatial_dependence", "NOT_ASSESSED"),
        "marginal_calibration": cal.get("marginal", "NOT_ASSESSED"),
        "joint_calibration": cal.get("joint", "NOT_ASSESSED"),
        "independent_replication": dep.get("independent_replication", "NOT_ESTABLISHED"),
        "bar_increment": 0,
    }


def audit_annotations(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    weights = data.get("annotation_weights")
    if isinstance(weights, list) and weights:
        rep = AnnotationSupportVsMass.from_weights(weights).to_dict()
        return {"ok": True, "support_vs_mass": rep, "bar_increment": 0}
    return {"ok": True, "support_vs_mass": None, "note": "No annotation_weights array in artifact.", "bar_increment": 0}


def audit_independence(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    ind = data.get("independence", {})
    assessment = AtlasIndependenceAssessment(
        n_observations=int(ind.get("n_observations", 0)),
        n_cells=int(ind.get("n_cells", 0)),
        n_spots=int(ind.get("n_spots", 0)),
        n_sections=int(ind.get("n_sections", 0)),
        n_slides=int(ind.get("n_slides", 0)),
        n_specimens=int(ind.get("n_specimens", 0)),
        n_unique_donors=int(ind.get("n_unique_donors", 0)),
        n_primary_atlases=int(ind.get("n_primary_atlases", 0)),
        n_primary_gwas=int(ind.get("n_primary_gwas", 0)),
        n_independent_gwas=int(ind.get("n_independent_gwas", 0)),
        n_analysis_methods=int(ind.get("n_analysis_methods", 1)),
    )
    return {"ok": True, "independence": assessment.to_dict(), "bar_increment": 0}


def compare_atlas_target(target: str) -> dict[str, Any]:
    data = _load_json_target(target)
    return {
        "ok": True,
        "evidence_id": data.get("evidence_id"),
        "reference_parity": data.get("method", {}).get("reference_parity", "NOT_VERIFIED"),
        "self_comparison_prohibited": True,
        "bar_increment": 0,
    }


def verify_atlas_target(target: str) -> dict[str, Any]:
    val = validate_atlas_target(target)
    obs = audit_observations(target)
    errors = list(val["errors"]) + list(obs["errors"])
    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "validation": val,
        "observations": obs,
        "bar_increment": 0,
    }
