"""Permanent 25-scenario Study 103E regression benchmark & ENTER-SIS 3.1 integrity suite (PLAN-001..034).

Every test uses explicit runtime checks so all scientific invariants remain active
under both ``python -m pytest`` and ``python -O -m pytest``.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from enter_genomics.contracts.guards import (
    ScientificInvariantError,
    require_bar_increment_zero,
    require_complete_panel,
    require_disjoint,
)
from enter_genomics.contracts.lineage import (
    DatasetLineage,
    OverlapClassification,
    account_independent_replications,
)
from enter_genomics.contracts.missingness import MissingDataPolicy, MissingReason
from enter_genomics.contracts.molecular import (
    MarginalQTL,
    MolecularPredictionWeight,
    detect_fabricated_weight_se,
    require_marginal_qtl_for_mr_or_coloc,
)
from enter_genomics.contracts.results import (
    IdentificationState,
    ObservationState,
    ScientificResultV3,
    ValidationState,
)
from enter_genomics.contracts.validation_witness import (
    MethodExecutionWitness,
    ValidationWitness,
    resolve_validation_state,
)
from enter_genomics.data import (
    DatasetDescriptor,
    RunOutcome,
    classify_run_outcome,
    compute_cache_key,
    validate_cache_entry,
    verify_gwas_chromosomes,
    verify_gzip_completeness,
)
from enter_genomics.design.longitudinal import (
    StudyDesignKind,
    paired_difference_ancova,
    separate_within_vs_between_arm,
)
from enter_genomics.diagnostics.kernels import (
    DenseLocusCertificate,
    InstrumentSelectionMode,
    InstrumentSelectionPolicy,
    InstrumentStrengthReport,
    MagmaBinaryDescriptor,
    PartialCorrelationMethod,
    acat_combine,
    correlated_stouffer_z,
    partial_correlation,
)
from enter_genomics.extensions.cellular_spatial import (
    build_sparse_spatial_graph,
    donor_pseudobulk_contrast,
    evaluate_spatial_sensitivity_gate,
)
from enter_genomics.extensions.epigenomics import (
    BiologicalScope,
    classify_biological_integration,
    cpg_overlaps_bed_half_open,
    ewas_inflation_audit,
)
from enter_genomics.extensions.pharmacovigilance import (
    PharmacovigilanceCount,
    PharmacovigilanceStatus,
    adjudicate_null_mr_pharmacovigilance,
    compute_ror_safe,
    separate_developmental_hypotheses,
    validate_snapshot_window,
)
from enter_genomics.extensions.transcriptomics import (
    ExpressionScale,
    FeatureIdentity,
    audit_feature_reliability,
    reconstruct_library_size,
    validate_nnls_deconvolution,
)
from enter_genomics.governance.hypothesis_policy import (
    ComponentSupportState,
    HypothesisPolicy,
    LogicalOperator,
    evaluate_compound_claim,
)
from enter_genomics.governance.linter import lint_manuscript_claims
from enter_genomics.governance.policy import GovernancePromotionError, PromotionPolicy
from enter_genomics.validation.predictive import (
    SubjectAwareEvaluationReport,
    ValidationMode,
    audit_feature_leakage,
    noninferiority_test,
    roc_auc_with_degeneracy_flags,
)
from enter_genomics.workflow.engine import _infer_evidence_direction
from enter_genomics.contracts.evidence_decision import EvidenceDirection

ROOT = Path(__file__).resolve().parents[2]


def test_103e_catalogue_and_seven_manifests_exist() -> None:
    cat = json.loads((ROOT / "benchmarks/studies/103e/regression_catalogue.json").read_text(encoding="utf-8"))
    if len(cat["scenarios"]) != 25:
        raise AssertionError(f"Expected 25 scenarios, got {len(cat['scenarios'])}")
    for letter in ("A", "B", "C", "D", "E", "F", "G"):
        mpath = ROOT / "studies/103e" / letter / "study.json"
        if not mpath.exists():
            raise AssertionError(f"Missing 103E manifest: {mpath}")


def test_103e_a_001_reject_mashr_prediction_weight_as_qtl() -> None:
    w = MolecularPredictionWeight("rs1", 0.25, "mashr_skin", "GTEx_v8", "cov_skin_v8")
    with pytest.raises(ScientificInvariantError):
        require_marginal_qtl_for_mr_or_coloc(w, analysis_kind="MR")
    with pytest.raises(ScientificInvariantError):
        require_marginal_qtl_for_mr_or_coloc(w, analysis_kind="COLOC")
    if not detect_fabricated_weight_se([0.2, -0.4, 0.8], [0.05, 0.1, 0.2]):
        raise AssertionError("Failed to detect fabricated |beta/se| == 4.0 signature")


def test_103e_a_002_pph4_never_increments_replication_count() -> None:
    lin = [
        DatasetLineage("gtex_sun", "GTEx_v8", "GTEx", "gtex_donors", "biopsy", "skin_sun", "rnaseq", "EUR", (), OverlapClassification.VERIFIED_INDEPENDENT),
        DatasetLineage("gtex_nosun", "GTEx_v8", "GTEx", "gtex_donors", "biopsy", "skin_nosun", "rnaseq", "EUR", (), OverlapClassification.SHARED_EXPOSURE_COHORT),
        DatasetLineage("unknown_ext", "EXT_1", "EXT", "unk", "biopsy", "skin", "rnaseq", "EUR", (), OverlapClassification.UNKNOWN_OVERLAP),
    ]
    acc = account_independent_replications(lin, pp_h4=0.95)
    if acc.n_verified_independent_cohorts != 1:
        raise AssertionError(f"PP.H4/shared/unknown must not inflate replication count: {acc}")


def test_103e_a_003_and_mr_coloc_certificates() -> None:
    with pytest.raises(ScientificInvariantError):
        InstrumentSelectionPolicy(mode=InstrumentSelectionMode.DISTANCE_PRUNED_EXPLORATORY_ONLY, allow_confirmatory_ivw=True)
    with pytest.raises(ScientificInvariantError):
        InstrumentStrengthReport(instrument_ids=("rs1",), per_instrument_f=(25.0,), estimator_label="IVW", mode=InstrumentSelectionMode.SINGLE_STRONG_CIS_WALD)
    cert = DenseLocusCertificate("chr11", "GRCh38", 500, 500, 480, 470, "GTEx_v8", "p_value_filtered_1e-5", True)
    if cert.eligible_for_coloc:
        raise AssertionError("p-value filtered QTL subset must not pass DenseLocusCertificate")


def test_103e_b_001_and_002_probe_ambiguity_and_floor_clamping() -> None:
    ambig = FeatureIdentity("209999_at", "PDE4C", "HGNC:8782", "ENSG00000105650", "Ensembl_112", mapped_gene_count=2)
    res_amb = audit_feature_reliability(ambig, [1.2, 2.3, 3.1, 4.0])
    if res_amb["estimable"] or "PROBE_MULTIMAPPING_RISK" not in res_amb["states"]:
        raise AssertionError(f"Ambiguous probe must be flagged: {res_amb}")
    floor_feat = FeatureIdentity("209998_at", "PDE4C", "HGNC:8782", "ENSG00000105650", "Ensembl_112", mapped_gene_count=1)
    res_fl = audit_feature_reliability(floor_feat, [0.0, 0.0, 0.0, 0.0], detection_floor=0.0)
    if res_fl["estimable"] or not res_fl["estimate"].is_missing:
        raise AssertionError(f"Floor-clamped probe must return Lifted.missing: {res_fl}")


def test_103e_c_001_002_003_donor_pseudobulk_404_and_spatial_sensitivity() -> None:
    # 103E-C-001: 200 cells from only 2 donors per group must abstain (INSUFFICIENT_DONORS)
    res_pb = donor_pseudobulk_contrast(
        cell_values=[1.0] * 100 + [0.0] * 100,
        donor_ids=["D1"] * 50 + ["D2"] * 50 + ["D3"] * 50 + ["D4"] * 50,
        group_labels=[1] * 100 + [0] * 100,
        min_donors_per_group=3,
    )
    if not res_pb["effect"].is_missing or res_pb["effect"].witness.reason is not MissingReason.INSUFFICIENT_DONORS:
        raise AssertionError(f"Expected INSUFFICIENT_DONORS: {res_pb}")

    # 103E-C-002: unavailable required replication cannot report SUCCESS
    outcome = classify_run_outcome(
        required_inputs_ok=False,
        integrity_ok=True,
        scientific_validation_ok=True,
        required_analyses_completed=1,
        required_analyses_total=2,
    )
    if outcome is not RunOutcome.FAILED_REQUIRED_INPUT:
        raise AssertionError(f"Expected FAILED_REQUIRED_INPUT, got {outcome}")

    # 103E-C-003: missing UMI sensitivity cannot pass spatial gate + sparse graph O(kN)
    gate = evaluate_spatial_sensitivity_gate(p_raw=0.001, p_umi_adjusted=None, p_immune_burden_adjusted=0.01)
    if gate["passed"] or gate["status"] != "INCOMPLETE_REQUIRED_SENSITIVITY":
        raise AssertionError(f"Missing spatial sensitivity must block promotion: {gate}")
    g = build_sparse_spatial_graph(np.array([[0.0, 0.0], [1.0, 0.0], [10.0, 10.0]]), radius=1.5)
    if g.nnz != 2:
        raise AssertionError(f"Expected 2 directed sparse edges, got {g.nnz}")


def test_103e_d_001_002_003_truncated_gwas_magma_and_static_report(tmp_path: Path) -> None:
    # 103E-D-001: truncated gzip & missing chromosomes 18-22
    gz_path = tmp_path / "trunc.gz"
    raw_bytes = gzip.compress(b"CHR\tSNP\tP\n1\trs1\t0.01\n")
    gz_path.write_bytes(raw_bytes[:-8])
    ok_stream, digest = verify_gzip_completeness(gz_path)
    cert = verify_gwas_chromosomes(
        dataset_id="GCST90244787",
        genome_build="GRCh38",
        chromosomes=[str(c) for c in range(1, 18)],
        n_variants=1000,
        content_sha256=digest,
        stream_complete=ok_stream,
    )
    if ok_stream or cert.valid or "18" not in cert.missing_autosomes:
        raise AssertionError(f"Truncated/incomplete GWAS must fail integrity: {cert}")

    # 103E-D-002: governed MAGMA binary descriptor
    bad_magma = MagmaBinaryDescriptor("/usr/bin/magma", "1.10", "short", "GRCh37", "a.annot", "ref", 1, False)
    if bad_magma.valid:
        raise AssertionError("Invalid MAGMA descriptor must not validate")

    # 103E-D-003: claim linter blocks static unsupported therapeutic superiority
    lint = lint_manuscript_claims("This confirms confirmed therapeutic superiority and a confirmed mechanism.")
    if lint["ok"] or len(lint["findings"]) < 2:
        raise AssertionError(f"Expected claim linter violations: {lint}")


def test_103e_e_001_to_005_leakage_partial_panel_noninferiority_and_pairing() -> None:
    # 103E-E-001: AMP / BARRIER overlap + NNLS target leakage
    with pytest.raises(ScientificInvariantError):
        require_disjoint(["SPINK5", "FLG", "DEFB4A"], ["SPINK5", "LOR", "IVL"], left_name="AMP", right_name="BARRIER")
    leak = audit_feature_leakage(
        signature_a=["SPINK5", "DEFB4A"],
        signature_b=["SPINK5", "FLG"],
        deconvolution_markers=["PDE4B", "IL13"],
        outcome_targets=["PDE4B"],
        train_subjects=["S1", "S2"],
        eval_subjects=["S2", "S3"],
    )
    if leak.passed or not leak.direct_feature_overlap or not leak.deconvolution_target_overlap or not leak.subject_overlap:
        raise AssertionError(f"Expected all three leakage types detected: {leak}")

    # 103E-E-002: partial tape panel rejected as FROZEN_INDUCTIVE
    with pytest.raises(ScientificInvariantError):
        require_complete_panel(["G1", "G2", "G3", "G4", "G5", "G6"], ["G1", "G2"])

    # 103E-E-003: Study E H14 formal noninferiority rejects delta=+0.014, SE=0.01274 at margin=-0.005
    ni = noninferiority_test(delta_estimate=0.0140, standard_error=0.01274, margin=-0.005)
    if ni["noninferiority_established"]:
        raise AssertionError(f"Lower 95% bound ({ni['lower_one_sided_bound']:.4f}) <= -0.005 must fail NI: {ni}")

    # 103E-E-004: subject overlap across folds blocked
    with pytest.raises(ScientificInvariantError):
        SubjectAwareEvaluationReport.audit_splits(
            train_subjects=["P1", "P2"],
            eval_subjects=["P2", "P3"],
            eval_labels=[1, 0],
            expected_features=["A", "B"],
            observed_features=["A", "B"],
            requested_mode=ValidationMode.FROZEN_INDUCTIVE,
        )

    # 103E-E-005: paired-difference ANCOVA + within-vs-between arm separation
    anc = paired_difference_ancova(
        subject_ids=["S1", "S2", "S3", "S4", "S5", "S6"],
        baseline_treat=[5.0, 4.8, 5.2, 5.1, 4.9, 5.3],
        followup_treat=[3.0, 3.1, 3.2, 2.9, 3.0, 3.1],
        baseline_ctrl=[5.0, 4.9, 5.1, 5.0, 4.8, 5.2],
        followup_ctrl=[4.8, 4.7, 4.9, 4.8, 4.7, 5.0],
        design=StudyDesignKind.SPLIT_BODY_RANDOMIZED,
    )
    if anc["treatment_effect"].is_missing or anc["n_complete_pairs"] != 6:
        raise AssertionError(f"Paired ANCOVA failed: {anc}")
    sep = separate_within_vs_between_arm(
        arm_a_change=-0.685, arm_a_p=0.001, arm_b_change=-0.232, arm_b_p=0.12, between_arm_p=0.192
    )
    if sep["comparative_superiority_supported"]:
        raise AssertionError("Non-significant between-arm p=0.192 cannot establish comparative superiority")


def test_103e_f_001_to_004_ewas_inflation_disease_scope_and_roc_degeneracy() -> None:
    # 103E-F-001: PBMC lambda_GC inflation + target/background parity
    audit = ewas_inflation_audit(
        target_p_values=[1e-6, 1e-5, 1e-4, 1e-3, 1e-2],
        background_p_values=[1e-6, 1e-5, 1e-4, 1e-3, 1e-2],
        target_fdr_frac=0.656,
        background_fdr_frac=0.654,
        pc1_phenotype_r=0.921,
    )
    if not audit["severe_global_structure_flagged"] or audit["target_specificity_resolved"]:
        raise AssertionError(f"Expected severe global inflation flag: {audit}")

    # 103E-F-002: psoriasis methylation + AD expression cannot promote direct AD regulation
    pso = BiologicalScope("psoriasis", "skin", "epidermis", "methylation")
    ad = BiologicalScope("atopic_dermatitis", "skin", "epidermis", "expression")
    integ = classify_biological_integration(pso, ad)
    if integ["direct_same_disease_regulation_eligible"] or integ["integration_scope"] != "CROSS_DISEASE_SAME_TISSUE":
        raise AssertionError(f"Cross-disease integration must be capped: {integ}")

    # 103E-F-003 & BED coordinate check
    if not cpg_overlaps_bed_half_open(101, [(100, 200)]) or cpg_overlaps_bed_half_open(100, [(100, 200)]):
        raise AssertionError("1-based CpG vs 0-based half-open BED overlap failed")

    # 103E-F-004: degenerate ROC AUC=1.0 flags PERFECT_SAMPLE_SEPARATION & never returns p_delong=1.0
    roc = roc_auc_with_degeneracy_flags([1, 1, 1, 0, 0, 0], [0.9, 0.8, 0.7, 0.2, 0.1, 0.05], comparator_auc=0.85, contrast_var=0.0)
    if "PERFECT_SAMPLE_SEPARATION" not in roc["flags"] or not roc["p_delong"].is_missing:
        raise AssertionError(f"Expected degenerate ROC & missing p_delong: {roc}")


def test_103e_g_001_to_005_pharmacovigilance_and_governance() -> None:
    # 103E-G-001: empty FAERS denominator returns typed missingness
    a = PharmacovigilanceCount(10, "q1", "2026-12-17", "faers_2026q4", PharmacovigilanceStatus.SUCCESS)
    b = PharmacovigilanceCount(0, "q2", "2026-12-17", "faers_2026q4", PharmacovigilanceStatus.VERIFIED_ZERO_REPORTS)
    c = PharmacovigilanceCount(50, "q3", "2026-12-17", "faers_2026q4", PharmacovigilanceStatus.SUCCESS)
    d = PharmacovigilanceCount(1000, "q4", "2026-12-17", "faers_2026q4", PharmacovigilanceStatus.SUCCESS)
    ror_res = compute_ror_safe(a, b, c, d)
    if not ror_res["ror"].is_missing:
        raise AssertionError(f"Empty FAERS denominator must return Lifted.missing: {ror_res}")

    # 103E-G-002: failed API call cannot carry 0
    with pytest.raises(ScientificInvariantError):
        PharmacovigilanceCount(0, "q_fail", "2026-12-17", "faers_2026q4", PharmacovigilanceStatus.RATE_LIMITED)
    win = validate_snapshot_window(run_date="2026-12-17", window_end_date="2026-12-31")
    if win["valid"]:
        raise AssertionError("Future snapshot end date must be flagged")

    # 103E-G-003 & 103E-G-005: missing chrX + null MR cannot confirm pharmacodynamic mechanism
    adj = adjudicate_null_mr_pharmacovigilance(mr_min_q=0.505, coloc_max_pp_h4=0.148, chr_x_covered=False)
    if adj["pharmacodynamic_mechanism_confirmed"] or adj["chr_x_status"] != MissingReason.CHR_X_NOT_COVERED.value:
        raise AssertionError(f"Unexpected null MR adjudication: {adj}")

    # 103E-G-004: separate replicated OPC index from unreplicated exposure index
    dev = separate_developmental_hypotheses(
        exposure_index_discovery_p=1.13e-13,
        exposure_index_replication_p=0.554,
        opc_index_discovery_p=1.32e-31,
        opc_index_replication_p=0.000158,
    )
    if dev["exposure_index_replicated"] or not dev["opc_myelination_replicated"] or dev["both_replicated"]:
        raise AssertionError(f"Developmental hypotheses must remain separate: {dev}")


def test_sis31_workflow_direction_policy_witness_and_kernels() -> None:
    # PLAN-007: default evidence direction is INCONCLUSIVE, never SUPPORTS
    if _infer_evidence_direction({"value": {"stat": 2.5}}) is not EvidenceDirection.INCONCLUSIVE:
        raise AssertionError("Uninterpreted result must default to EvidenceDirection.INCONCLUSIVE")

    # PLAN-009 & PLAN-010: ValidationWitness + MethodExecutionWitness
    if resolve_validation_state(observed=True, validation_witness=None) is not ValidationState.COMPUTED_UNVALIDATED:
        raise AssertionError("Observed result without ValidationWitness must be COMPUTED_UNVALIDATED")
    vw = ValidationWitness("R_coloc", "5.2.3", "sha256_abc", {"pp_h4": 0.82}, {"pp_h4": 0.8201}, 1e-3, 1e-3, True, "W=0.04")
    if resolve_validation_state(observed=True, validation_witness=vw) is not ValidationState.REFERENCE_COMPARED:
        raise AssertionError("Passing ValidationWitness must yield REFERENCE_COMPARED")
    with pytest.raises(ScientificInvariantError):
        MethodExecutionWitness.build(
            requested_engine="enter-mr",
            requested_method="ivw_mre",
            executed_engine="local_notebook",
            executed_method="ivw_and_wald_mr",
            implementation_kind="local_fallback",
            package_version="0.0.0",
            source_commit="none",
            inputs={},
            parameters={},
            fallback_used=False,
        )

    # PLAN-031: ALL_OF compound claim stays PARTIALLY_SUPPORTED when 1 of 3 is inconclusive
    comp = evaluate_compound_claim(
        "103E_E_H9",
        operator=LogicalOperator.ALL_OF,
        component_states={
            "TH1_PDE4": ComponentSupportState.SUPPORTED,
            "GPCR_CAMP": ComponentSupportState.SUPPORTED,
            "PDE4B": ComponentSupportState.INCONCLUSIVE,
        },
    )
    if comp.overall_state != "PARTIALLY_SUPPORTED":
        raise AssertionError(f"Expected PARTIALLY_SUPPORTED, got {comp.overall_state}")

    # PLAN-012: Correlated Stouffer covariance-aware vs independence-assuming + ACAT
    st = correlated_stouffer_z([2.0, 2.0], cov_matrix=[[1.0, 0.8], [0.8, 1.0]])
    if st["covariance_mode"] != "COVARIANCE_AWARE" or st["z_combined"].unwrap() >= 2.8:
        raise AssertionError(f"Correlated Stouffer failed to deflate correlated Zs: {st}")
    ac = acat_combine([0.01, None, 0.5])
    if ac["n_missing"] != 1 or ac["p_value"].is_missing:
        raise AssertionError(f"ACAT handling failed: {ac}")

    # Cache key changes when annotation digest or genome build changes
    k1 = compute_cache_key(
        input_content_digest="abc", parser_version="1", schema_version="1",
        analysis_parameters={"w": 1}, genome_build="GRCh38", annotation_digest="ann1", method_version="0.3.0",
    )
    k2 = compute_cache_key(
        input_content_digest="abc", parser_version="1", schema_version="1",
        analysis_parameters={"w": 1}, genome_build="GRCh38", annotation_digest="ann2", method_version="0.3.0",
    )
    if k1 == k2:
        raise AssertionError("Annotation digest change must invalidate cache key")

    # NNLS failure never returns uniform 1/n_ct
    nnls_fail = validate_nnls_deconvolution(
        signature_matrix=np.array([[1.0, 0.0], [0.0, 1.0]]),
        bulk_vector=np.array([-1.0, -2.0]),
        n_total_transcriptome_genes=20000,
    )
    if not nnls_fail["weights"].is_missing:
        raise AssertionError("Failed NNLS must return Lifted.missing, never uniform 1/n_ct")

    # Pre-logged matrix cannot reconstruct raw library size
    lib = reconstruct_library_size([1.2, 2.3], scale=ExpressionScale.LOG1P_CP10K)
    if not lib.is_missing or lib.witness.reason is not MissingReason.INVALID_SCALE:
        raise AssertionError("Prelogged matrix must fail closed on library reconstruction")
