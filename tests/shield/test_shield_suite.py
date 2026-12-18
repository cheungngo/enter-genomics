"""Comprehensive ENTER-SHIELD abstract verification suite (ENTER-SHIELD-ABSTRACT-001: SH-B001..SH-B052)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from enter_genomics.cli.main import main as cli_main
from enter_genomics.contracts.exchanges import ExchangeContractError, PredictionWeightSet
from enter_genomics.contracts.missingness import Lifted
from enter_genomics.contracts.shield import (
    CheckRecord,
    CheckState,
    CohortOverlapStatus,
    DirectedTransferContract,
    PolygenicWeightSet,
    QCDisposition,
    RankingNestingStatus,
    RegularizationKind,
    ScientificTransformationWitness,
    TransformationClass,
    TransformationWitnessError,
    adjudicate_checks,
    apply_declared_regularization,
    assess_local_correlation,
    assess_matrix_numerics,
    assess_nested_selection,
    assess_spectral_truncation,
    assess_stacking_geometry,
    bounded_loss_tv_bound,
    classify_module_gene_evidence,
    compute_boundary_assessment,
    validate_prs_not_twas_weight,
)
from enter_genomics.contracts.variants import (
    CanonicalVariant,
    MatrixCertificate,
    MatrixCertificateError,
    MatrixKind,
    VariantUniverse,
    permute_ld_and_effects,
    reorient_alleles,
)
from enter_genomics.registry import verify_registries
from enter_genomics.research_registry import (
    get_research_program,
    load_initiatives,
    load_manuscript_lineage,
    load_proof_obligations,
    load_shield_invariants,
    verify_research_registries,
)
from enter_genomics.workflow.dispatch import EmpiricalDispatchRefusedError
from enter_genomics.workflow.engine import run_study_plan, verify_bundle
from enter_genomics.workflow.manifest import compile_plan


def _sample_variants() -> tuple[CanonicalVariant, ...]:
    return (
        CanonicalVariant("GRCh38", "1", 1000, "A", "G", "rs1"),
        CanonicalVariant("GRCh38", "1", 2000, "C", "T", "rs2"),
        CanonicalVariant("GRCh38", "1", 3000, "G", "A", "rs3"),
    )


def test_matrix_inertia_singularity_indefiniteness_and_nonfinite() -> None:
    """SH-B001..SH-B005: identity PD, duplicate cols singular PSD (not invalid), indefinite invalid, NaN invalid."""
    id_res = assess_matrix_numerics(np.eye(3), matrix_id="SH-B001")
    assert id_res.inertia.positive_definite and not id_res.singular and not id_res.invalid

    sing = np.array([[1.0, 1.0, 0.0], [1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    sing_res = assess_matrix_numerics(sing, matrix_id="SH-B002")
    assert sing_res.rank == 2
    assert sing_res.inertia.positive_semidefinite and sing_res.singular
    assert not sing_res.invalid  # SHIELD-INV-003: singular PSD LD is not automatically invalid
    assert not sing_res.inverse_available

    indef = np.array([[1.0, 0.9, 0.9], [0.9, 1.0, -0.9], [0.9, -0.9, 1.0]])
    indef_res = assess_matrix_numerics(indef, matrix_id="SH-B004", matrix_role="correlation")
    assert indef_res.inertia.indefinite and indef_res.invalid

    nan_mat = np.array([[1.0, np.nan], [np.nan, 1.0]])
    nan_res = assess_matrix_numerics(nan_mat, matrix_id="SH-B005")
    assert not nan_res.finite and nan_res.invalid


def test_signed_reorientation_permutation_and_regularization_parent_preservation() -> None:
    """SH-B006..SH-B010: signed reorientation & permutation preserve quadratic form; regularization preserves parent."""
    variants = _sample_variants()
    u = VariantUniverse.from_variants("u1", variants, source_dataset="ds1")
    R = np.array([[1.0, 0.5, -0.2], [0.5, 1.0, 0.3], [-0.2, 0.3, 1.0]])
    z = np.array([2.0, -1.5, 0.7])
    cert = MatrixCertificate.issue(R, matrix_id="M1", matrix_kind=MatrixKind.SIGNED_LD_R, universe=u, reference_population="EUR")

    R_p, z_p, _, cert_p = reorient_alleles(R, z, variants, [True, False, True], cert)
    assert np.isclose(z @ np.linalg.solve(R, z), z_p @ np.linalg.solve(R_p, z_p))
    assert cert_p.parent_certificate == cert.matrix_sha256

    R_perm, z_perm, _, cert_perm = permute_ld_and_effects(R, z, variants, [2, 0, 1], cert)
    assert np.isclose(z @ np.linalg.solve(R, z), z_perm @ np.linalg.solve(R_perm, z_perm))
    assert cert_perm.parent_certificate == cert.matrix_sha256

    # SH-B009: SQUARED_LD_R2 cannot undergo signed allele reorientation
    cert_r2 = MatrixCertificate.issue(R ** 2, matrix_id="M1_R2", matrix_kind=MatrixKind.SQUARED_LD_R2, universe=u, reference_population="EUR")
    with pytest.raises(MatrixCertificateError):
        reorient_alleles(R ** 2, z, variants, [True, False, False], cert_r2)

    # SH-B010: Declared regularization creates distinct matrix without mutating original
    R_orig_copy = R.copy()
    R_reg, wit = apply_declared_regularization(R, matrix_id="M1", kind=RegularizationKind.FIXED_DIAGONAL_ADJUSTMENT, ridge=0.05)
    assert np.array_equal(R, R_orig_copy)
    assert wit.parent_sha256 != wit.derived_sha256
    assert np.isclose(wit.spectral_perturbation_norm_2, 0.05)


def test_spectator_lava_spectral_truncation_and_denominator_separation() -> None:
    """SH-B013..SH-B021: 99% trace retention can lose 100% of target; zero denom -> missing; raw out-of-range preserved."""
    R = np.array([[100.0, 0.0], [0.0, 1.0]])
    x = np.array([0.0, 1.0])
    trunc = assess_spectral_truncation(R, matrix_id="SH-B013", k=1, target_vector=x)
    assert trunc.retained_trace_fraction > 0.99
    assert np.isclose(trunc.target_quadratic_full or 0.0, 1.0)
    assert np.isclose(trunc.target_quadratic_retained or 0.0, 0.0)
    assert np.isclose(trunc.target_relative_loss or 0.0, 1.0)

    ev_zero = assess_local_correlation(
        region_id="B1", trait_a="T1", trait_b="T2", h2_a=0.0, h2_b=0.05, cov_g=0.01, reference_identity="REF1"
    )
    assert not ev_zero.local_genetic_covariance.is_missing
    assert ev_zero.local_genetic_correlation.is_missing
    assert ev_zero.denominator_status == "LOCAL_CORRELATION_UNAVAILABLE"

    ev_oor = assess_local_correlation(
        region_id="B2", trait_a="T1", trait_b="T2", h2_a=0.01, h2_b=0.01, cov_g=0.015, reference_identity="REF1"
    )
    assert ev_oor.out_of_range_warning is True
    assert np.isclose(ev_oor.local_genetic_correlation.unwrap(), 1.5)  # Raw estimate preserved, not clipped


def test_cutcert_plexus_boundary_nesting_and_connector_separation() -> None:
    """SH-B023..SH-B030: boundary fraction, zero-volume missingness, hub connector vs gene promotion, adaptive nesting."""
    b_a = compute_boundary_assessment(
        module_id="A", network_id="N1", module_nodes=["g1", "g2"], edges=[("g1", "g2", 90.0), ("g1", "ext", 20.0)]
    )
    assert np.isclose(b_a.boundary_fraction.unwrap(), 20.0 / 200.0)
    assert b_a.disconnected_components == 1

    b_zero = compute_boundary_assessment(module_id="Z", network_id="N1", module_nodes=["g1", "g2"], edges=[])
    assert b_zero.boundary_fraction.is_missing
    assert b_zero.disconnected_components == 2

    hub = classify_module_gene_evidence(gene_id="HUB1", in_enriched_module=True, is_network_hub=True, individual_gene_p=None)
    assert hub["status"] == "NETWORK_CONNECTOR"
    assert hub["individual_gene_promoted"] is False

    fixed = assess_nested_selection([["A", "B", "C"], ["A", "B"], ["A"]], is_frozen_ranking=True)
    assert fixed["nested"] is True and fixed["status"] == RankingNestingStatus.FROZEN_RANKING_NESTED.value

    adaptive = assess_nested_selection([["A", "B", "C", "D"], ["C", "A", "B"]], is_frozen_ranking=False)
    assert adaptive["nested"] is False and adaptive["status"] == RankingNestingStatus.SCHEDULE_DEPENDENT.value


def test_pullback_xpass_prs_stacking_bounds_and_exchange_separation() -> None:
    """SH-B034..SH-B042: collinear stacking, bounded-loss guard, PRS-vs-TWAS rejection, enter_prs import."""
    import enter_prs

    caps = enter_prs.get_capabilities()
    assert caps["component_id"] == "ENG-PRS"
    assert caps["promotable"] is False and caps["bar_increment"] == 0

    sg_dup = assess_stacking_geometry(np.array([[1.0, 1.0], [1.0, 1.0]]), ("S1", "S2"))
    assert sg_dup.prediction_function_status == "COMBINED_PREDICTION_STABLE"
    assert sg_dup.component_attribution_status == "COMPONENT_ATTRIBUTION_UNIDENTIFIED"

    sg_col = assess_stacking_geometry(np.array([[1.0, 0.99], [0.99, 1.0]]), ("S1", "S2"))
    assert sg_col.condition_number is not None and np.isclose(sg_col.condition_number, 199.0)
    assert sg_col.component_attribution_status == "COMPONENT_WEIGHTS_ILL_CONDITIONED"

    with pytest.raises(ValueError):
        bounded_loss_tv_bound(loss_upper_bound=None, joint_tv_distance=0.2)
    assert np.isclose(bounded_loss_tv_bound(loss_upper_bound=2.0, joint_tv_distance=0.25), 0.5)

    u = VariantUniverse.from_variants("u_prs", _sample_variants(), source_dataset="gwas1")
    prs_w = PolygenicWeightSet("prs1", "trait1", u, (0.1, -0.2, 0.3), "EUR")
    with pytest.raises(ExchangeContractError):
        validate_prs_not_twas_weight(prs_w)
    twas_w = PredictionWeightSet("twas1", "GENE1", u, (0.1, -0.2, 0.3), Lifted.observed(0.2))
    assert validate_prs_not_twas_weight(twas_w) is twas_w

    t_fwd = DirectedTransferContract("POP_A", "POP_B", "A", "B", "OK", "OK", 0.9, CohortOverlapStatus.KNOWN_OVERLAP)
    t_rev = DirectedTransferContract("POP_B", "POP_A", "B", "A", "OK", "OK", 0.9, CohortOverlapStatus.KNOWN_INDEPENDENT)
    assert t_fwd.transfer_direction != t_rev.transfer_direction
    assert not t_fwd.independent_evaluation_allowed and t_rev.independent_evaluation_allowed


def test_edgegate_adjudication_and_transformation_preservation() -> None:
    """SH-B019 / SH-B048: three-state adjudication & information-reducing claim ceiling."""
    req = frozenset({"Q0", "Q1", "Q2"})
    rec_pass = (
        CheckRecord("Q0", CheckState.PASS, "Q0", witness_id="w0"),
        CheckRecord("Q1", CheckState.PASS, "Q1", witness_id="w1"),
        CheckRecord("Q2", CheckState.PASS, "Q2", witness_id="w2"),
    )
    assert adjudicate_checks(req, rec_pass) == QCDisposition.PASS_WITHIN_SCOPE

    rec_missing = rec_pass[:2]
    assert adjudicate_checks(req, rec_missing) == QCDisposition.INCONCLUSIVE

    rec_unres = rec_pass[:2] + (CheckRecord("Q2", CheckState.UNRESOLVED, "Q2", reason="Statistical residual ambiguous"),)
    assert adjudicate_checks(req, rec_unres) == QCDisposition.INCONCLUSIVE

    rec_def = rec_pass[:2] + (CheckRecord("Q2", CheckState.VERIFIED_DEFECT, "Q2", witness_id="w2", reason="Duplicate ID"),)
    assert adjudicate_checks(req, rec_def) == QCDisposition.EXCLUDED_DEFECT

    # Conclusive check without witness must raise even under python -O
    with pytest.raises(ValueError):
        CheckRecord("Q0", CheckState.PASS, "Q0", witness_id=None)

    # Information-reducing transformation cannot raise claim level
    with pytest.raises(TransformationWitnessError):
        ScientificTransformationWitness(
            transformation_id="t1",
            transformation_class=TransformationClass.INFORMATION_REDUCING,
            source_representation="SIGNED_LD_R",
            target_representation="SQUARED_LD_R2",
            source_digest="a",
            target_digest="b",
            invertibility_status="NON_INVERTIBLE",
            claim_level_increased=True,
        )


def test_empirical_dispatch_refusal_and_multitask_workflow(tmp_path: Path) -> None:
    """SH-B043 & SH-B044: empirical mode refuses synthetic fallback; 2 LDSC tasks produce separate results/witnesses."""
    emp_manifest = {
        "schema_version": "1.0",
        "study": {"id": "EMP-TEST-001", "mode": "empirical", "seed": 42},
        "data": {"genome_build": "GRCh38", "datasets": {"gwas": {"dataset_id": "gwas1"}}},
        "analysis": {"ldsc": {"enabled": True}},
    }
    emp_plan = compile_plan(emp_manifest)
    with pytest.raises(EmpiricalDispatchRefusedError):
        run_study_plan(emp_plan, tmp_path / "emp_out")

    # Multi-task same-engine manifest
    mt_manifest = {
        "schema_version": "1.0",
        "study": {"id": "MT-SYNTH-001", "mode": "synthetic_validation", "seed": 42},
        "data": {"genome_build": "GRCh38", "datasets": {"gwas": {"dataset_id": "gwas1"}}},
        "analysis": {
            "tasks": [
                {"task_id": "architecture.global_rg", "engine": "ldsc", "method_id": "ldsc.rg.cross_trait"},
                {"task_id": "architecture.local_covariance", "engine": "ldsc", "method_id": "ldsc.h2.snp"},
            ]
        },
    }
    mt_plan = compile_plan(mt_manifest)
    out = run_study_plan(mt_plan, tmp_path / "mt_out")
    assert "architecture.global_rg" in out["bundle_data"]["tasks"]
    assert "architecture.local_covariance" in out["bundle_data"]["tasks"]
    assert verify_bundle(tmp_path / "mt_out")["ok"] is True
    # Config digest separated from content digest (SH-B051)
    l1 = out["bundle_data"]["ledgers"]["data"][0]
    assert l1["dataset_content_digest"] is None
    assert l1["provenance_scope"] == "configuration_only"


def test_shield_registries_transfer_cert_and_cli() -> None:
    """Verify SHIELD registries (8 programs, 22 manuscripts, 48 obligations, 36 invariants), Transfer-Cert, and CLI."""
    assert verify_registries()["ok"] is True
    reg = verify_research_registries()
    assert reg["ok"] is True
    assert reg["shield"]["program_count"] == 8
    assert reg["shield"]["manuscript_count"] == 22
    assert reg["shield"]["obligation_count"] == 48
    assert reg["shield"]["invariant_count"] == 36
    assert len(load_initiatives()) >= 3
    assert get_research_program("SHIELD-R1")["name"] == "Spectator-LAVA"
    assert len(load_proof_obligations("SHIELD-R4")) == 12
    assert len(load_shield_invariants()) == 36
    assert len(load_manuscript_lineage("SHIELD-R3")["transfers"]) == 5

    from enter_fmap.transfer import ShieldIdentificationReason, assess_observation_fibre

    tf = assess_observation_fibre(
        research_id="SHIELD-R3",
        target_id="target_risk",
        compatible_target_values=["risk=0.0", "risk=1.0"],
        reasons=[ShieldIdentificationReason.FEATURE_DISTRIBUTION_INSUFFICIENT],
    )
    assert tf.identification_state.value == "PARTIALLY_IDENTIFIED"

    # CLI smoke checks
    assert cli_main(["shield", "inspect"]) == 0
    assert cli_main(["shield", "validate", "studies/shield_abstract/manifest.json"]) == 0
    assert cli_main(["shield", "audit-matrix", "studies/shield_abstract/matrix.json"]) == 0
    assert cli_main(["shield", "audit-network", "studies/shield_abstract/network.json"]) == 0
    assert cli_main(["shield", "audit-transfer", "studies/shield_abstract/transfer.json"]) == 0
    assert cli_main(["shield", "audit-boundaries", "studies/shield_abstract/preflight.json"]) == 0
    assert cli_main(["shield", "verify", "studies/shield_abstract/manifest.json"]) == 0
    assert cli_main(["shield", "report", "studies/shield_abstract/manifest.json", "--offline"]) == 0
