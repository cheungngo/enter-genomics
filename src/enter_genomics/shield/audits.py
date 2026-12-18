"""ENTER-SHIELD audit, validation, comparison, and verification handlers for CLI and API."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from enter_genomics.contracts.shield import (
    CheckRecord,
    CheckState,
    CohortOverlapStatus,
    DirectedTransferContract,
    TransferStatus,
    adjudicate_checks,
    assess_local_correlation,
    assess_matrix_numerics,
    assess_nested_selection,
    assess_spectral_truncation,
    assess_stacking_geometry,
    classify_module_gene_evidence,
    compute_boundary_assessment,
)
from enter_genomics.research_registry import (
    load_shield_capabilities,
    load_shield_invariants,
    verify_research_registries,
)
from enter_genomics.version import BAR_INCREMENT


def _load_json(target: str | Path) -> dict[str, Any]:
    p = Path(target)
    if not p.exists():
        raise FileNotFoundError(f"SHIELD target not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def inspect_shield_target(target: str | None = None) -> dict[str, Any]:
    if target is None:
        reg = verify_research_registries()
        return {
            "initiative": "ENTER-SHIELD",
            "status": "CONTRACTS_IMPLEMENTED",
            "experimental": True,
            "promotable": False,
            "bar_increment": BAR_INCREMENT,
            "capabilities": load_shield_capabilities(),
            "invariant_count": len(load_shield_invariants()),
            "registry_ok": reg["ok"],
        }
    return _load_json(target)


def validate_shield_target(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    errors: list[str] = []
    if data.get("bar_increment", 0) != 0:
        errors.append("bar_increment must be 0.")
    gov = data.get("governance", {})
    if isinstance(gov, dict) and gov.get("promotable") is True:
        errors.append("Experimental SHIELD artifacts cannot set promotable=true (ADR-005).")
    if isinstance(gov, dict) and gov.get("bar_increment", 0) != 0:
        errors.append("governance.bar_increment must be 0.")
    return {"ok": len(errors) == 0, "errors": errors, "bar_increment": BAR_INCREMENT}


def audit_matrix(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    mat = np.asarray(data["matrix"], dtype=np.float64)
    assess = assess_matrix_numerics(
        mat,
        matrix_id=str(data.get("matrix_id", "SHIELD-MATRIX")),
        matrix_role=str(data.get("matrix_role", "correlation")),
    )
    out = assess.to_dict()
    if "truncation_k" in data:
        tvec = np.asarray(data["target_vector"], dtype=np.float64) if "target_vector" in data else None
        trunc = assess_spectral_truncation(mat, matrix_id=assess.matrix_id, k=int(data["truncation_k"]), target_vector=tvec)
        out["spectral_truncation"] = trunc.to_dict()
    out["ok"] = not assess.invalid
    return out


def audit_representation(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    kind = str(data.get("matrix_kind", "SIGNED_LD_R"))
    signed_preserved = kind == "SIGNED_LD_R"
    return {
        "ok": True,
        "matrix_kind": kind,
        "signed_information_preserved": signed_preserved,
        "status": "SIGNED_PRESERVED" if signed_preserved else "SIGNED_INFORMATION_LOST",
        "bar_increment": BAR_INCREMENT,
    }


def audit_orientation(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    mat = np.asarray(data["matrix"], dtype=np.float64)
    z = np.asarray(data["z"], dtype=np.float64)
    flips = np.asarray(data.get("flip_mask", [False] * len(z)), dtype=bool)
    signs = np.where(flips, -1.0, 1.0)
    d = np.diag(signs)
    r_p = d @ mat @ d
    z_p = signs * z
    eig_diff = float(np.max(np.abs(np.linalg.eigvalsh(mat) - np.linalg.eigvalsh(r_p))))
    is_identity = bool(np.allclose(mat, np.eye(mat.shape[0])))
    return {
        "ok": eig_diff < 1e-10,
        "eigenvalue_max_diff": eig_diff,
        "identity_non_identifiable_counterexample": is_identity,
        "orientation_identifiable_from_spectrum_alone": not is_identity,
        "bar_increment": BAR_INCREMENT,
    }


def audit_boundaries(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    req = frozenset(data.get("required_checks", ["Q0_artifact", "Q1_variant", "Q2_orientation", "Q3_matrix"]))
    recs = tuple(
        CheckRecord(
            check_id=str(r["check_id"]),
            state=CheckState(str(r["state"])),
            layer=str(r.get("layer", "Q5")),
            witness_id=r.get("witness_id"),
            reason=str(r.get("reason", "")),
        )
        for r in data.get("records", [])
    )
    disp = adjudicate_checks(req, recs)
    return {
        "ok": disp.value != "EXCLUDED_DEFECT",
        "disposition": disp.value,
        "required_checks": sorted(req),
        "bar_increment": BAR_INCREMENT,
    }


def audit_reference(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    ref_pop = str(data.get("reference_population", "UNKNOWN"))
    target_pop = str(data.get("target_population", "UNKNOWN"))
    compatible = ref_pop == target_pop and ref_pop != "UNKNOWN"
    return {
        "ok": True,
        "reference_population": ref_pop,
        "target_population": target_pop,
        "reference_compatibility": "DECLARED_MATCH" if compatible else "REFERENCE_MISMATCH_UNRESOLVED",
        "bar_increment": BAR_INCREMENT,
    }


def audit_dependence(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    ev = assess_local_correlation(
        region_id=str(data.get("region_id", "ABSTRACT-BLOCK-001")),
        trait_a=str(data.get("trait_a", "TRAIT_A")),
        trait_b=str(data.get("trait_b", "TRAIT_B")),
        h2_a=data.get("h2_a"),
        h2_b=data.get("h2_b"),
        cov_g=data.get("cov_g"),
        reference_identity=str(data.get("reference_identity", "ABSTRACT-REF")),
    )
    out = ev.to_dict()
    out["external_information_available"] = bool(data.get("external_information_available", False))
    out["assortative_mating_identified"] = False
    out["ok"] = True
    return out


def audit_network(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    edges = [(str(u), str(v), float(w)) for u, v, w in data.get("edges", [])]
    b = compute_boundary_assessment(
        module_id=str(data.get("module_id", "MOD-001")),
        network_id=str(data.get("network_id", "NET-001")),
        module_nodes=[str(n) for n in data.get("module_nodes", [])],
        edges=edges,
    )
    out = b.to_dict()
    if "rankings_by_step" in data:
        out["nesting"] = assess_nested_selection(
            data["rankings_by_step"],
            is_frozen_ranking=bool(data.get("is_frozen_ranking", False)),
            has_ties=bool(data.get("has_ties", False)),
        )
    if "hub_gene" in data:
        hg = data["hub_gene"]
        out["hub_attribution"] = classify_module_gene_evidence(
            gene_id=str(hg["gene_id"]),
            in_enriched_module=bool(hg.get("in_enriched_module", True)),
            is_network_hub=bool(hg.get("is_network_hub", True)),
            individual_gene_p=hg.get("individual_gene_p"),
        )
    out["ok"] = True
    return out


def audit_transfer(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    contract = DirectedTransferContract(
        source_study_id=str(data.get("source_study_id", "SRC")),
        target_study_id=str(data.get("target_study_id", "TGT")),
        source_population_definition=str(data.get("source_population", "UNSPECIFIED")),
        target_population_definition=str(data.get("target_population", "UNSPECIFIED")),
        phenotype_comparability=str(data.get("phenotype_comparability", "UNVERIFIED")),
        measurement_comparability=str(data.get("measurement_comparability", "UNVERIFIED")),
        feature_overlap_fraction=float(data.get("feature_overlap_fraction", 0.0)),
        tuning_evaluation_overlap=CohortOverlapStatus(str(data.get("tuning_evaluation_overlap", "UNKNOWN_OVERLAP"))),
        conditional_outcome_verified=bool(data.get("conditional_outcome_verified", False)),
        status=TransferStatus(str(data.get("status", "CONDITIONAL_RELATIONSHIP_UNVERIFIED"))),
    )
    out = contract.to_dict()
    if "stacking_correlation" in data:
        sg = assess_stacking_geometry(
            np.asarray(data["stacking_correlation"], dtype=np.float64),
            tuple(str(c) for c in data.get("component_names", [f"C{i}" for i in range(len(data["stacking_correlation"]))])),
        )
        out["stacking_geometry"] = sg.to_dict()
    out["ok"] = True
    return out


def audit_independence(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    methods = list(data.get("methods", []))
    primary_gwas = list(dict.fromkeys(data.get("primary_gwas", [])))
    return {
        "ok": True,
        "n_analysis_methods": len(methods),
        "n_independent_primary_gwas": len(primary_gwas),
        "independent_gwas_replication": "NOT_ESTABLISHED" if len(primary_gwas) <= 1 else "MULTIPLE_PRIMARY_STUDIES_DECLARED",
        "bar_increment": BAR_INCREMENT,
    }


def compare_shield_target(target: str | Path) -> dict[str, Any]:
    data = _load_json(target)
    return {
        "ok": True,
        "reference_methods": data.get("reference_methods", []),
        "difference_classification": data.get("difference_classification", "ESTIMAND_DIFFERENCE"),
        "reference_parity": "NOT_VERIFIED",
        "bar_increment": BAR_INCREMENT,
    }


def verify_shield_target(target: str | Path) -> dict[str, Any]:
    val = validate_shield_target(target)
    reg = verify_research_registries()
    return {
        "ok": bool(val["ok"] and reg["ok"]),
        "artifact_validation": val,
        "registry_verification": reg.get("shield", {}),
        "bar_increment": BAR_INCREMENT,
    }
