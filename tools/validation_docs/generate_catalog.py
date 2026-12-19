"""Deterministically generate machine-readable external validation catalogs under docs/catalog/."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (
    CATALOG_DIR,
    CLAIM_VERDICTS,
    COMPARATOR_MATURITY,
    EVIDENCE_HIERARCHY,
    EXECUTION_PROFILES,
    GOVERNANCE_CLASSES,
    PERFORMANCE_AUDIT_LEVELS,
    REG_DIR,
    SNAPSHOT_STATES,
    VALIDATION_DIMENSIONS,
    VALIDATION_OUTCOMES,
    load_json,
    load_toml,
    require,
    write_json_deterministic,
)


def build_all_catalogs() -> dict[str, dict[str, Any]]:
    sources = load_toml(REG_DIR / "sources.toml")
    crosswalks = load_toml(REG_DIR / "crosswalks.toml")
    snap = load_json(REG_DIR / "snapshots.lock.json")

    require(snap.get("bar_increment") == 0, "VALDOC-INV-017: bar_increment must be 0.")

    validation_summary = {
        "schema_version": "1.0",
        "programme": sources["programme"]["id"],
        "programme_name": sources["programme"]["name"],
        "programme_repository": sources["programme"]["repository"],
        "target": "ENTER-Genomics",
        "target_version": snap["target"]["version"],
        "target_commit": snap["target"]["commit"],
        "validator_version": snap["validator"]["version"],
        "validator_commit": snap["validator"]["commit"],
        "snapshot_id": snap["snapshot_id"],
        "snapshot_status": snap["snapshot_status"],
        "registered_principal_studies": snap["programme_counts"]["registered_principal_studies"],
        "primary_studies": snap["programme_counts"]["primary_studies"],
        "integrated_studies": snap["programme_counts"]["integrated_studies"],
        "planned_expansion_studies": snap["programme_counts"]["planned_expansion_studies"],
        "meta_validation_challenges": snap["programme_counts"]["meta_validation_challenges"],
        "validation_dimensions": list(VALIDATION_DIMENSIONS),
        "aggregate_validation_score_permitted": False,
        "validation_gate_count": snap["programme_counts"]["validation_gates"],
        "governance_challenges_v2_count": snap["programme_counts"]["governance_challenges_v2"],
        "empirical_validation_complete": False,
        "independent_reproduction_established": False,
        "blanket_validation_permitted": False,
        "clinical_validation_established": False,
        "experimental_promotion_permitted": False,
        "controlled_vocabularies": {
            "validation_outcomes": sorted(VALIDATION_OUTCOMES),
            "claim_verdicts": sorted(CLAIM_VERDICTS),
            "snapshot_states": sorted(SNAPSHOT_STATES),
            "execution_profiles": list(EXECUTION_PROFILES),
            "evidence_hierarchy": [
                {"level": lv, "evidence_type": et, "permitted_interpretation": pi}
                for lv, et, pi in EVIDENCE_HIERARCHY
            ],
            "comparator_maturity": [
                {"level": lv, "meaning": mn} for lv, mn in COMPARATOR_MATURITY
            ],
            "governance_evidence_classes": [
                {"level": lv, "meaning": mn} for lv, mn in GOVERNANCE_CLASSES
            ],
            "performance_audit_levels": [
                {"level": lv, "meaning": mn} for lv, mn in PERFORMANCE_AUDIT_LEVELS
            ],
        },
        "historical_pilot_0_1_0": snap["historical_pilot_0_1_0"],
        "negative_and_unresolved_findings": snap["negative_and_unresolved_findings"],
        "bar_increment": 0,
    }

    studies_payload = {
        "schema_version": "1.0",
        "snapshot_id": snap["snapshot_id"],
        "validator_commit": snap["validator"]["commit"],
        "principal_study_count": len(snap["studies"]),
        "principal_studies": [
            {
                "study_id": s["study_id"],
                "title": s["title"],
                "slug": s["slug"],
                "mode": s["mode"],
                "genome_build": s["genome_build"],
                "target_capability": s["target_capability"],
                "priority": s["priority"],
                "datasets": s["datasets"],
                "registration_status": "PREREGISTERED",
                "execution_status": "NOT_VERIFIED",
                "empirical_completion": False,
                "target_revision_verified": False,
                "independent_reproduction": "NOT_VERIFIED",
                "scientific_claim_status": "NOT_EVALUATED",
                "doc_path": f"docs/validation/studies/{s['study_id']}.md",
                "source_path": s["source_path"],
                "bar_increment": 0,
            }
            for s in snap["studies"]
        ],
        "planned_expansion_studies": [
            {"study_id": f"EV-{n}", "status": "PLANNED", "counted_as_principal": False}
            for n in range(501, 511)
        ],
        "meta_validation": {
            "programme_id": "EV-700",
            "challenges": [f"EV-{n}" for n in range(701, 709)],
            "counted_as_empirical_genomic_datasets": False,
        },
        "bar_increment": 0,
    }

    engines_list = []
    for eng in crosswalks["engines"]:
        slug = eng["name"].lower().replace("_", "-")
        engines_list.append({
            "engine_id": eng["id"],
            "name": eng["name"],
            "core_engine": eng["core_engine"],
            "experimental": eng["experimental"],
            "active_registered_studies": eng["active_studies"],
            "planned_studies": eng["planned_studies"],
            "dimensions": {d: "NE" for d in VALIDATION_DIMENSIONS},
            "scientific_status": "Experimental" if eng["experimental"] else "Evidence pending verification",
            "blanket_pass_permitted": False,
            "validation_card_path": f"docs/validation/engines/{slug}.md",
        })
    engines_payload = {
        "schema_version": "1.0",
        "snapshot_id": snap["snapshot_id"],
        "blanket_engine_pass_prohibited": True,
        "registered_engine_count": len(engines_list),
        "engines": engines_list,
        "orchestration": {
            "engine_id": "ENG-ORCHESTRATION",
            "name": "ENTER-Genomics orchestration",
            "dimensions": {d: "NE" for d in VALIDATION_DIMENSIONS},
            "scientific_status": "Evidence pending verification",
            "validation_card_path": "docs/validation/engines/enter-genomics.md",
        },
        "workspace_unregistered_packages": crosswalks.get("workspace_unregistered_packages", []),
        "bar_increment": 0,
    }

    gates_payload = {
        "schema_version": "1.0",
        "snapshot_id": snap["snapshot_id"],
        "gate_count": len(snap["gates"]),
        "automatic_platform_gate_equivalence_prohibited": True,
        "gates": snap["gates"],
        "bar_increment": 0,
    }

    claims_payload = {
        "schema_version": "1.0",
        "snapshot_id": snap["snapshot_id"],
        "allowed_verdicts": sorted(CLAIM_VERDICTS),
        "claims": [
            {
                "claim_id": c["id"],
                "engine": c["engine"],
                "capability_id": c["capability_id"],
                "statement": c["statement"],
                "required_dimensions": c.get("required_dimensions", []),
                "required_studies": c.get("required_studies", []),
                "experimental": bool(c.get("experimental", False)),
                "execution_verified": False,
                "claim_verdict": "EXPERIMENTAL_NON_PROMOTABLE" if c.get("experimental") else "NOT_EVALUATED",
                "evidence_artifacts": [],
                "bar_increment": 0,
            }
            for c in snap["scientific_claims"]
        ],
        "bar_increment": 0,
    }

    sources_payload = {
        "schema_version": "1.0",
        "programme": sources["programme"],
        "policy": sources["policy"],
        "pinned_digests": sources["pinned_digests"],
        "comparators": snap["evidence"]["comparator_identities"],
        "public_datasets": snap["datasets"],
        "governance_challenges_v2": snap["governance_challenges"],
        "bar_increment": 0,
    }

    return {
        "validation.json": validation_summary,
        "validation-studies.json": studies_payload,
        "validation-engines.json": engines_payload,
        "validation-gates.json": gates_payload,
        "validation-claims.json": claims_payload,
        "validation-sources.json": sources_payload,
    }


def main() -> int:
    catalogs = build_all_catalogs()
    for fname, payload in catalogs.items():
        write_json_deterministic(CATALOG_DIR / fname, payload)
    print(f"generate_catalog: OK ({len(catalogs)} validation JSON catalogs written to docs/catalog/).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
