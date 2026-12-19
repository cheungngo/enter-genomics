"""EG-VALDOC 40-case documentation regression test suite (VD-001 through VD-040).

All guards use explicit ValidationDocGuardError exceptions so they remain active
under both standard Python and ``python -O``.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "validation_docs"))

from _common import (  # noqa: E402
    CATALOG_DIR,
    CLAIM_VERDICTS,
    REG_DIR,
    VAL_DOCS_DIR,
    VALIDATION_DIMENSIONS,
    VALIDATION_OUTCOMES,
    ValidationDocGuardError,
    compute_selective_metrics,
    load_json,
    load_toml,
    validate_empirical_claim,
    validate_governance_claim,
    validate_outcome_transition,
    validate_pgs_audit_claim,
)
from audit_claims import audit_repository_claims  # noqa: E402
from check_crosswalks import verify_crosswalks  # noqa: E402
from check_freshness import classify_freshness  # noqa: E402
from generate_catalog import build_all_catalogs  # noqa: E402
from import_snapshot import import_snapshot_file  # noqa: E402
from verify_snapshot import verify_snapshot_dict  # noqa: E402


def _load_valid() -> tuple[dict, dict]:
    return load_json(REG_DIR / "snapshots.lock.json"), load_toml(REG_DIR / "sources.toml")


# --- A. Provenance integrity (VD-001 .. VD-008) ---

def test_vd_001_valid_snapshot_accepted() -> None:
    snap, sources = _load_valid()
    warnings = verify_snapshot_dict(snap, sources, expected_target_version="0.4.0")
    assert isinstance(warnings, list)


def test_vd_002_missing_target_commit_rejected_for_current() -> None:
    snap, sources = _load_valid()
    bad = copy.deepcopy(snap)
    bad["snapshot_status"] = "CURRENT"
    bad["target"]["commit"] = None
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(bad, sources)


def test_vd_003_missing_validator_commit_rejected() -> None:
    snap, sources = _load_valid()
    bad = copy.deepcopy(snap)
    bad["validator"]["commit"] = None
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(bad, sources)


def test_vd_004_incorrect_report_checksum_rejected() -> None:
    snap, sources = _load_valid()
    bad = copy.deepcopy(snap)
    bad["evidence"]["report_digest"] = "0" * 64
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(bad, sources)


def test_vd_005_incorrect_protocol_checksum_rejected() -> None:
    snap, sources = _load_valid()
    bad = copy.deepcopy(snap)
    bad["protocol"]["digest"] = "f" * 64
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(bad, sources)


def test_vd_006_target_version_mismatch_detected() -> None:
    snap, sources = _load_valid()
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(snap, sources, expected_target_version="9.9.9")


def test_vd_007_stale_evidence_classified_correctly() -> None:
    snap, _ = _load_valid()
    verified = copy.deepcopy(snap)
    verified["target"]["commit"] = "a" * 40
    verified["target"]["revision_verified"] = True
    assert classify_freshness(verified, current_target_version="0.5.0") == "STALE"
    assert classify_freshness(verified, current_target_version="0.4.0", current_target_commit="b" * 40) == "STALE"
    assert classify_freshness(verified, current_target_version="0.4.0", current_target_commit="a" * 40) == "CURRENT"


def test_vd_008_invalidated_dependencies_propagate() -> None:
    snap, sources = _load_valid()
    bad_digest = snap["protocol"]["digest"]
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(snap, sources, invalidated_digests={bad_digest})


# --- B. Scientific status integrity (VD-009 .. VD-016) ---

def test_vd_009_blocked_data_cannot_become_passed() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("BLOCKED_DATA", "PASSED")


def test_vd_010_blocked_capability_cannot_become_passed() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("BLOCKED_CAPABILITY", "PASSED")


def test_vd_011_blocked_comparator_cannot_become_passed() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("BLOCKED_COMPARATOR", "PASSED")


def test_vd_012_inconclusive_distinct_from_failure() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("INCONCLUSIVE", "FAILED")


def test_vd_013_not_started_distinct_from_missing_data() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("NOT_STARTED", "BLOCKED_DATA")


def test_vd_014_invalid_evidence_cannot_support_claims() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_outcome_transition("INVALID_EVIDENCE", "PASSED")


def test_vd_015_inapplicability_requires_justification() -> None:
    snap, sources = _load_valid()
    bad = copy.deepcopy(snap)
    bad["gates"][0]["current_verified_status"] = "NOT_APPLICABLE"
    bad["gates"][0].pop("inapplicability_justification", None)
    with pytest.raises(ValidationDocGuardError):
        verify_snapshot_dict(bad, sources)


def test_vd_016_unverified_revision_cannot_receive_current_certification() -> None:
    snap, _ = _load_valid()
    assert classify_freshness(snap, current_target_version="0.4.0") == "TARGET_REVISION_UNVERIFIED"


# --- C. Evidence interpretation (VD-017 .. VD-024) ---

def test_vd_017_reference_fixture_not_empirical() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_empirical_claim("reference", is_preflight_only=False, claims_empirical_pass=True)


def test_vd_018_governance_self_test_not_target_validation() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_governance_claim("G0", claims_target_enforcement=True)


def test_vd_019_published_pgs_retrieval_not_reproduction() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_pgs_audit_claim("LEVEL_A_PUBLISHED_RETRIEVED", claims_reproduction=True)


def test_vd_020_study_registration_not_execution() -> None:
    studies = load_json(CATALOG_DIR / "validation-studies.json")["principal_studies"]
    assert all(s["registration_status"] == "PREREGISTERED" and s["empirical_completion"] is False for s in studies)


def test_vd_021_execution_does_not_imply_identification() -> None:
    txt = (VAL_DOCS_DIR / "interpretation-boundaries.md").read_text(encoding="utf-8")
    assert "Statistical identification" in txt


def test_vd_022_shared_signal_does_not_imply_mediation() -> None:
    txt = (VAL_DOCS_DIR / "engines" / "enter-coloc.md").read_text(encoding="utf-8")
    assert "PP.H4" in txt and "does not imply causal mediation" in txt


def test_vd_023_estimator_agreement_not_independent_replication() -> None:
    txt = (VAL_DOCS_DIR / "dataset-dependencies.md").read_text(encoding="utf-8")
    assert "independent cohort replication" in txt


def test_vd_024_experimental_cannot_auto_promote() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    assert val["experimental_promotion_permitted"] is False
    claims = load_json(CATALOG_DIR / "validation-claims.json")["claims"]
    for c in claims:
        if c["experimental"]:
            assert c["claim_verdict"] == "EXPERIMENTAL_NON_PROMOTABLE"


# --- D. Catalogue and documentation completeness (VD-025 .. VD-032) ---

def test_vd_025_all_20_principal_studies_represented() -> None:
    studies = load_json(CATALOG_DIR / "validation-studies.json")["principal_studies"]
    assert len(studies) == 20
    for s in studies:
        assert (ROOT / s["doc_path"]).exists()


def test_vd_026_all_nine_registered_engines_represented() -> None:
    engines = load_json(CATALOG_DIR / "validation-engines.json")["engines"]
    assert len(engines) == 9
    assert (VAL_DOCS_DIR / "engines" / "enter-genomics.md").exists()


def test_vd_027_all_16_validation_gates_represented() -> None:
    gates = load_json(CATALOG_DIR / "validation-gates.json")["gates"]
    assert len(gates) == 16
    assert [g["gate_id"] for g in gates] == [f"VAL-{i:02d}" for i in range(1, 17)]


def test_vd_028_all_five_validation_dimensions_represented() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    assert tuple(val["validation_dimensions"]) == VALIDATION_DIMENSIONS


def test_vd_029_all_10_validation_outcomes_recognized() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    assert set(val["controlled_vocabularies"]["validation_outcomes"]) == VALIDATION_OUTCOMES
    assert len(VALIDATION_OUTCOMES) == 10


def test_vd_030_all_9_claim_verdicts_recognized() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    assert set(val["controlled_vocabularies"]["claim_verdicts"]) == CLAIM_VERDICTS
    assert len(CLAIM_VERDICTS) == 9


def test_vd_031_planned_studies_separated_from_active() -> None:
    verify_crosswalks()
    sc = load_json(CATALOG_DIR / "validation-studies.json")
    assert len(sc["planned_expansion_studies"]) == 10
    assert all(p["counted_as_principal"] is False for p in sc["planned_expansion_studies"])


def test_vd_032_historical_evidence_preserved() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    pilot = val["historical_pilot_0_1_0"]
    assert pilot["programme_version"] == "0.1.0"
    assert pilot["applicability_to_v2"] == "HISTORICAL_ONLY"
    assert pilot["pgs_catalog_pilot"]["accession"] == "PGS005000"
    assert (VAL_DOCS_DIR / "reports" / "historical-pilot.md").exists()


# --- E. Governance and reproducibility (VD-033 .. VD-040) ---

def test_vd_033_negative_findings_cannot_disappear(tmp_path: Path) -> None:
    snap, _ = _load_valid()
    bad = copy.deepcopy(snap)
    bad["negative_and_unresolved_findings"] = []
    export_file = tmp_path / "bad_export.json"
    export_file.write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(ValidationDocGuardError):
        import_snapshot_file(export_file, lock_path=REG_DIR / "snapshots.lock.json")


def test_vd_034_contradictory_findings_remain_accessible() -> None:
    txt = (VAL_DOCS_DIR / "reports" / "negative-findings.md").read_text(encoding="utf-8")
    for fid in ("NF-001", "NF-002", "NF-003", "NF-004"):
        assert fid in txt


def test_vd_035_regeneration_is_deterministic() -> None:
    c1 = build_all_catalogs()
    c2 = build_all_catalogs()
    assert json.dumps(c1, sort_keys=True) == json.dumps(c2, sort_keys=True)


def test_vd_036_offline_documentation_generation_succeeds() -> None:
    for script in ("verify_snapshot.py", "generate_catalog.py", "generate_markdown.py", "audit_claims.py", "check_crosswalks.py"):
        res = subprocess.run([sys.executable, str(ROOT / "tools" / "validation_docs" / script)], capture_output=True, text=True)
        assert res.returncode == 0, res.stdout + res.stderr


def test_vd_037_standard_and_optimized_python_enforce_identical_guards() -> None:
    code = (
        "import sys; sys.path.insert(0, 'tools/validation_docs'); "
        "from _common import validate_outcome_transition, ValidationDocGuardError\n"
        "try:\n"
        "  validate_outcome_transition('BLOCKED_DATA', 'PASSED')\n"
        "  sys.exit(2)\n"
        "except ValidationDocGuardError:\n"
        "  sys.exit(0)\n"
    )
    for args in ([sys.executable, "-c", code], [sys.executable, "-O", "-c", code]):
        res = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
        assert res.returncode == 0, res.stdout + res.stderr


def test_vd_038_empirical_preflight_cannot_satisfy_empirical_completion() -> None:
    with pytest.raises(ValidationDocGuardError):
        validate_empirical_claim("empirical", is_preflight_only=True, claims_empirical_pass=True)
    # Also verify zero-denominator selective metrics remain missing (None), never 0.0
    m = compute_selective_metrics(n_eligible=10, n_decisive=0, n_incorrect_decisive=0)
    assert m["selective_risk"] is None
    assert m["selective_risk_status"] == "MISSING_ZERO_DENOMINATOR"


def test_vd_039_no_aggregate_validation_score_generated() -> None:
    val = load_json(CATALOG_DIR / "validation.json")
    assert val["aggregate_validation_score_permitted"] is False
    assert audit_repository_claims() == []


def test_vd_040_bar_increment_remains_zero() -> None:
    snap, sources = _load_valid()
    val = load_json(CATALOG_DIR / "validation.json")
    assert snap["bar_increment"] == 0
    assert sources["policy"]["bar_increment"] == 0
    assert val["bar_increment"] == 0
