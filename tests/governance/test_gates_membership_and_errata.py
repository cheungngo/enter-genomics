"""Tests for P0 Gate A/B/C exact set-membership, profile-aware Gate P, errata, and claim linting."""

from __future__ import annotations

import pytest

from enter_genomics.governance import (
    CANONICAL_ERRATA,
    ComponentGateInventory,
    GateStatus,
    check_claim_requirements,
    discover_declared_workspace_packages,
    discover_migration_packages,
    evaluate_platform_gates,
    lint_manuscript_claims,
    list_canonical_errata,
)
from enter_genomics.research_registry import verify_research_registries


def test_component_gate_inventory_exact_membership() -> None:
    inv = ComponentGateInventory.evaluate(
        gate_id="B",
        membership_scope="workspace_packages",
        required=["a", "b", "c"],
        declared=["a", "b", "c"],
        available=["a", "b", "d"],
    )
    assert inv.exact_match is False
    assert inv.missing == ("c",)
    assert inv.unexpected == ("d",)


def test_gates_separate_migration_and_workspace_packages() -> None:
    mig = set(discover_migration_packages())
    ws = set(discover_declared_workspace_packages())
    assert len(mig) == 7
    assert "enter-fmap" in ws and "enter-prs" in ws
    assert "enter-fmap" not in mig and "enter-prs" not in mig

    res = evaluate_platform_gates(profile="structural")
    assert res["release_ready"] is True
    gates_by_id = {g["gate_id"]: g for g in res["gates"]}
    assert gates_by_id["A"]["status"] == GateStatus.PASSED.value
    assert gates_by_id["B"]["status"] == GateStatus.PASSED.value
    assert gates_by_id["B"]["inventory"]["exact_match"] is True
    assert gates_by_id["P"]["status"] == GateStatus.PASSED.value


def test_gate_p_rejects_unwitnessed_not_applicable_and_unexecuted_pass() -> None:
    # Unwitnessed NOT_APPLICABLE on a required gate must fail Gate P with INVALID_EVIDENCE
    arts = {
        gid: {"status": "PASSED", "executed": True, "evidence_verified": True, "evidence": "ok"}
        for gid in ("D", "E", "F", "H", "I", "J", "K", "L", "M", "N", "O")
    }
    arts["I"] = {"status": "NOT_APPLICABLE", "executed": True, "evidence": "skipped without witness"}
    res_na = evaluate_platform_gates(profile="integrated", evidence_artifacts=arts)
    assert res_na["release_ready"] is False
    gate_p = {g["gate_id"]: g for g in res_na["gates"]}["P"]
    assert gate_p["status"] == GateStatus.INVALID_EVIDENCE.value

    # PASSED with executed=False must be downgraded to INVALID_EVIDENCE
    arts["I"] = {"status": "PASSED", "executed": False, "evidence": "claimed pass without execution"}
    res_unexec = evaluate_platform_gates(profile="integrated", evidence_artifacts=arts)
    assert res_unexec["release_ready"] is False
    gate_i = {g["gate_id"]: g for g in res_unexec["gates"]}["I"]
    assert gate_i["status"] == GateStatus.INVALID_EVIDENCE.value

    # All required gates executed & verified -> Gate P PASSED
    arts["I"] = {"status": "PASSED", "executed": True, "evidence_verified": True, "evidence": "verified"}
    res_ok = evaluate_platform_gates(profile="integrated", evidence_artifacts=arts)
    assert res_ok["release_ready"] is True


def test_canonical_errata_and_structural_claim_lint() -> None:
    errata = list_canonical_errata()
    assert len(errata) == 10
    assert len(CANONICAL_ERRATA) == 10
    by_id = {e["erratum_id"]: e for e in errata}
    assert by_id["ERR-003"]["target_id"] == "EG-ALG-05"
    assert by_id["ERR-003"]["status"] == "WITHDRAWN"
    assert by_id["ERR-004"]["status"] == "DOCUMENTARY_ONLY"

    # Single-scalar insufficiency (EG-710)
    bad = check_claim_requirements(claim_level="CAUSAL", supporting_evidence_fields=["p_value"])
    assert bad["sufficient"] is False
    assert any("Single-scalar insufficiency" in v for v in bad["violations"])

    good = check_claim_requirements(
        claim_level="CAUSAL",
        supporting_evidence_fields=["mr_ivw", "coloc_pp_h4"],
        has_identification_audit=True,
        has_independence_audit=True,
        has_sensitivity_audit=True,
    )
    assert good["sufficient"] is True

    # Fixed regex word-boundary linter
    lint_bad = lint_manuscript_claims("This GWAS proves causality and missing values replaced with 0.0.")
    assert lint_bad["ok"] is False
    rules = {f["rule"] for f in lint_bad["findings"]}
    assert "CAUSAL_OVERCLAIM" in rules
    assert "MISSINGNESS_ZERO_COERCION" in rules


def test_research_registries_include_discriminate_and_evidence() -> None:
    reg = verify_research_registries()
    assert reg["ok"] is True
    assert reg["initiative_count"] >= 5
    assert reg["discriminate"]["program_count"] == 14
    assert reg["discriminate"]["obligation_count"] == 70
    assert reg["discriminate"]["invariant_count"] == 44
    assert reg["evidence"]["program_count"] == 12
    assert reg["evidence"]["invariant_count"] == 30
