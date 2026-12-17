"""Mandatory scientific invariant tests (FMAP-INV-001..025, FMAP-B003..B010)."""

from __future__ import annotations

import pytest

import enter_fmap
from enter_fmap import (
    BAR_INCREMENT,
    CalibrationAssessment,
    CalibrationStatus,
    CertificationClass,
    ClaimCertificate,
    Decision,
    EquivalenceKind,
    EquivalenceWitness,
    EvidenceBundle,
    ExecutionStatus,
    GovernanceDecision,
    IdentificationAssessment,
    IdentificationStatus,
    MatrixPropertyStatus,
    MethodIdentity,
    MethodStatus,
    MissingnessState,
    MissingWitness,
    NumericalAssessment,
    count_independent_evidence,
    verify_all_gates,
)
from enter_fmap.exceptions import (
    CertificationError,
    EquivalenceContractError,
    ExperimentalPromotionError,
    MissingnessViolationError,
    NumericalContractError,
    ScientificInvariantError,
    UnsupportedMethodIdentityError,
)


def test_bar_increment_and_namespace_quarantine() -> None:
    assert BAR_INCREMENT == 0
    assert not hasattr(enter_fmap, "FIBRE_SUSIE")
    assert not hasattr(enter_fmap, "QUARANTINE_SUSIE")
    assert not hasattr(enter_fmap, "HERALDED_CTWAS")
    assert not hasattr(enter_fmap, "ENTER_CERT")


def test_missingness_distinct_from_observed_zero() -> None:
    z = MissingWitness("beta", MissingnessState.OBSERVED_ZERO, observed_value=0.0)
    m = MissingWitness("beta", MissingnessState.NOT_MEASURED, reason="not collected")
    assert z.is_observed_zero and not z.is_missing
    assert m.is_missing and m.observed_value is None
    with pytest.raises(MissingnessViolationError):
        m.as_float()
    with pytest.raises(MissingnessViolationError):
        MissingWitness("beta", MissingnessState.NOT_MEASURED, observed_value=0.0)


def test_governance_guards_survive_optimized_python() -> None:
    with pytest.raises(ScientificInvariantError):
        GovernanceDecision(bar_increment=1)
    with pytest.raises(ExperimentalPromotionError):
        GovernanceDecision(experimental=True, promotable=True)
    with pytest.raises(ScientificInvariantError):
        GovernanceDecision(causal_promotion=True)
    with pytest.raises(ScientificInvariantError):
        GovernanceDecision(clinical_promotion=True)
    with pytest.raises(UnsupportedMethodIdentityError):
        MethodIdentity("FMAP-R1", status=MethodStatus.STABLE_INFRASTRUCTURE, implementation_verified=False)


def test_certification_and_calibration_guards() -> None:
    with pytest.raises(CertificationError):
        ClaimCertificate("C1", "Unqualified claim", Decision.CERTIFIED)
    with pytest.raises(CertificationError):
        EvidenceBundle(
            result_id="fail-01",
            method=MethodIdentity("FMAP-R4"),
            execution_status=ExecutionStatus.EXECUTION_FAILED,
            certification_decision=Decision.EXCLUDED,
        )
    with pytest.raises(ScientificInvariantError):
        CalibrationAssessment(status=CalibrationStatus.NOT_ASSESSED, coverage_guarantee="95%")
    cert = ClaimCertificate(
        claim_id="C0-01",
        claim_statement="Artifact SHA-256 verified",
        decision=Decision.CERTIFIED,
        scope="C0 artifact integrity only",
        certification_class=CertificationClass.C0_ARTIFACT_INTEGRITY,
        evidence_refs=("sha256:abc",),
        verification_witnesses=("w-001",),
    )
    assert cert.decision is Decision.CERTIFIED


def test_numerical_and_equivalence_guards() -> None:
    with pytest.raises(NumericalContractError):
        NumericalAssessment(modification_status=MatrixPropertyStatus.MODIFIED)
    with pytest.raises(NumericalContractError):
        NumericalAssessment(
            modification_status=MatrixPropertyStatus.MODIFIED,
            original_artifact_identity="orig-1",
            transformation_witnesses=("ridge-1e-4",),
            scientific_compatibility_status="established_by_repair",
        )
    with pytest.raises(EquivalenceContractError):
        EquivalenceWitness("w1", EquivalenceKind.APPROXIMATE_SIMILARITY, ("a", "b"), "metric", transitivity_assumed=True)
    with pytest.raises(EquivalenceContractError):
        IdentificationAssessment(
            status=IdentificationStatus.PARTIALLY_IDENTIFIED,
            point_identified=True,
            identified_set=("a", "b"),
        )


def test_duplicate_evidence_non_inflation_and_all_gates() -> None:
    dedup = count_independent_evidence(["cohort-A", "cohort-A", "cohort-B", "cohort-A"])
    assert dedup["raw_record_count"] == 4
    assert dedup["independent_source_count"] == 2
    assert dedup["duplicate_count"] == 2
    rep = verify_all_gates()
    assert rep.passed is True
    assert rep.bar_increment == 0
