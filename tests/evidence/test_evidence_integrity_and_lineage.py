"""Tests for ENTER-EVIDENCE integrity contracts, EvidenceGraph dependence, MatrixCertificate hardening, abstention, and ENTER-LINEAGE."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

from enter_genomics.contracts.evidence_integrity import (
    AnnotationProvenance,
    AnnotationProvenanceKind,
    CertifiedDecisionRecord,
    CompetingExplanationSet,
    ConditionClosureState,
    CounterexampleWitness,
    HeraldedAssessment,
    IdentificationCondition,
    ImplicationRelation,
    OperationalStatus,
    SelectionRule,
    SelectionUniquenessState,
    TargetRecoveryAssessment,
    ThreeWayDecision,
)
from enter_genomics.contracts.variants import (
    CanonicalVariant,
    MatrixCertificate,
    MatrixCertificateError,
    MatrixKind,
    VariantUniverse,
    permute_ld_and_effects,
    reorient_alleles,
    subset_ld_and_effects,
)
from enter_genomics.evidence import (
    DependenceStatus,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
    assess_consensus_explanations,
    assess_implication_witness,
    assess_persistence_and_influence,
    assess_supply_certificate,
    assess_synergy_and_redundancy,
    assess_target_coverage_and_recovery,
)
from enter_genomics.workflow.abstention import AbstentionReason, AbstentionRecord, AttemptOutcome, ComputationAttempt


def test_evidence_graph_missing_edge_is_unknown_dependence_not_verified_independent() -> None:
    g = EvidenceGraph()
    g.add_node("ds:A", EvidenceNodeType.DATASET, "Cohort A", content_digest="digest_a")
    g.add_node("ds:B", EvidenceNodeType.DATASET, "Cohort B", content_digest="digest_b")
    g.add_node("ds:C", EvidenceNodeType.DATASET, "Cohort C", content_digest="digest_c")
    g.add_edge("ds:A", "ds:C", EvidenceEdgeType.VERIFIED_INDEPENDENT, "independent recruitment verified")

    assert g.pair_dependence_status("ds:A", "ds:B") is DependenceStatus.UNKNOWN_DEPENDENCE
    assert g.pair_dependence_status("ds:A", "ds:C") is DependenceStatus.VERIFIED_INDEPENDENT

    g.add_edge("ds:B", "ds:C", EvidenceEdgeType.PARTIAL_OVERLAP, "ukb overlap")
    assert g.pair_dependence_status("ds:B", "ds:C") is DependenceStatus.PARTIAL_OVERLAP

    summary = g.count_independent_primary_datasets()
    assert summary["verified_independent_pairs"] == 1
    assert summary["unknown_dependence_pairs"] == 1


def test_matrix_certificate_parent_verification_bijection_and_subset() -> None:
    variants = [
        CanonicalVariant("GRCh38", "1", 100, "A", "G"),
        CanonicalVariant("GRCh38", "1", 200, "C", "T"),
        CanonicalVariant("GRCh38", "1", 300, "G", "A"),
    ]
    u = VariantUniverse.from_variants("u1", variants, source_dataset="ds1")
    R = np.array([[1.0, 0.5, 0.2], [0.5, 1.0, 0.3], [0.2, 0.3, 1.0]])
    eff = np.array([0.1, -0.2, 0.3])
    cert = MatrixCertificate.issue(R, matrix_id="m1", matrix_kind=MatrixKind.SIGNED_LD_R, universe=u, reference_population="EUR")

    # Tampered matrix must fail parent verification before reorientation
    R_bad = R.copy()
    R_bad[0, 1] = 0.99
    with pytest.raises(MatrixCertificateError):
        reorient_alleles(R_bad, eff, variants, [True, False, False], cert)

    # Duplicate or subset indices rejected by permute_ld_and_effects
    with pytest.raises(MatrixCertificateError):
        permute_ld_and_effects(R, eff, variants, [0, 0, 1], cert)
    with pytest.raises(MatrixCertificateError):
        permute_ld_and_effects(R, eff, variants, [0, 2], cert)

    # Explicit subset_ld_and_effects succeeds and records exclusions
    r_sub, b_sub, v_sub, cert_sub = subset_ld_and_effects(R, eff, variants, [0, 2], cert)
    assert r_sub.shape == (2, 2)
    assert b_sub.shape == (2,)
    assert len(v_sub) == 2
    assert cert_sub.parent_certificate == cert.matrix_sha256


def test_abstention_record_and_evidence_integrity_contracts() -> None:
    with pytest.raises(ValueError):
        AbstentionRecord("t1", "enter-mr", AbstentionReason.TIMEOUT, "exceeded 60s", substituted_zero=True)
    with pytest.raises(ValueError):
        AbstentionRecord("t1", "enter-mr", AbstentionReason.NON_CONVERGENCE, "failed", counts_as_null_evidence=True)

    rec = AbstentionRecord("t1", "enter-mr", AbstentionReason.TIMEOUT, "exceeded 60s")
    att = ComputationAttempt("att1", "t1", "enter-mr", "empirical_execution", "empirical_backend", AttemptOutcome.ABSTAINED, abstention=rec)
    assert att.to_dict()["abstention"]["substituted_zero"] is False

    # DOES_NOT_IMPLY != IMPLIES_NOT (EG-702)
    with pytest.raises(ValueError):
        CounterexampleWitness("W1", "A", "B", ImplicationRelation.DOES_NOT_IMPLY, "counterexample", proves_negation=True)
    w = assess_implication_witness(witness_id="W2", premise="high PP.H4", conclusion="causal mediation", witness_construction="shared pleiotropic variant")
    assert w.proves_negation is False

    # Identifiability-Gate-MR (EG-703) & Three-way decision separation (EG-709)
    with pytest.raises(ValueError):
        IdentificationCondition("C1", "No horizontal pleiotropy", ConditionClosureState.CLOSED, evidence_ref=None)
    with pytest.raises(ValueError):
        CertifiedDecisionRecord("R1", "MR", ThreeWayDecision.SUPPORTED_WITHIN_SCOPE, OperationalStatus.ABSTAINED)

    # AnnotationProvenance (EG-707)
    with pytest.raises(ValueError):
        AnnotationProvenance("ann1", AnnotationProvenanceKind.FITTED_ON_SAME_DATA, independent_of_outcome=True)
    sup = assess_supply_certificate([
        AnnotationProvenance("ann_ext", AnnotationProvenanceKind.EXTERNALLY_SUPPLIED, "GTEx", "UKB", independent_of_outcome=True)
    ])
    assert sup["supply_certified_external"] is True

    # SelectionRule (EG-714), Heralded (EG-708), CompetingExplanationSet (EG-713)
    with pytest.raises(ValueError):
        SelectionRule("S1", "max_score", ("G1", "G2"), SelectionUniquenessState.UNIQUE_UNDER_RULE)
    h = HeraldedAssessment("locus1", availability="OBSERVED", resolution="COARSE_LD_BLOCK", quality="HIGH_IMP")
    assert h.bar_increment == 0
    with pytest.raises(ValueError):
        CompetingExplanationSet("locus1", ("H1", "H2"), forced_single_winner=True)
    cons = assess_consensus_explanations("locus1", ("H1", "H2", "H3"), eliminated_explanations=("H3",))
    assert cons.compatible_explanations == ("H1", "H2")

    # Target recovery != full reconstruction (EG-711)
    tr = assess_target_coverage_and_recovery([[1.0, 1.0]], [1.0, 1.0], target_id="sum")
    assert tr.target_recoverable is True and tr.full_parameter_recoverable is False
    with pytest.raises(ValueError):
        TargetRecoveryAssessment("bad", target_recoverable=False, full_parameter_recoverable=True, target_coverage_kappa=0.0, relative_null_projection_rho=1.0)

    # Synergy/redundancy & persistence/influence
    sr = assess_synergy_and_redundancy(["d1", "d1", "d2"], [0.5, 0.5, 0.4])
    assert sr["redundancy_detected"] is True
    assert sr["unique_source_digests"] == 2
    pi = assess_persistence_and_influence([0.2, 0.25, -0.9], labels=["s1", "s2", "outlier"])
    assert pi["most_influential_item"] == "outlier"
    assert pi["sign_persistent_under_loo"] is False


def test_manuscript_lineage_host_c_eg_alg_05_and_mismatches() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo_root / "tools" / "research"))
    from manuscript_identity import ManuscriptIdentity, TransferMaturity, audit_manuscript_lineage_records

    with pytest.raises(ValueError):
        ManuscriptIdentity("EG-ALG-05", "bad", "math", TransferMaturity.ABSTRACT_FORMULATED)
    with pytest.raises(ValueError):
        ManuscriptIdentity("Host-C-001", "host c", "companion", TransferMaturity.DOCUMENTARY_ONLY, genomic_transfer_allowed=True)

    audit_fail = audit_manuscript_lineage_records([
        {"manuscript_id": "APP-MISALIGN-01", "transfer_maturity": "DOCUMENTARY_ONLY", "genomic_transfer_allowed": False}
    ])
    assert audit_fail["ok"] is False
    audit_ok = audit_manuscript_lineage_records([
        {"manuscript_id": "APP-MISALIGN-01", "transfer_maturity": "DOCUMENTARY_ONLY", "genomic_transfer_allowed": False, "reconciliation_note": "reconciled"}
    ])
    assert audit_ok["ok"] is True
