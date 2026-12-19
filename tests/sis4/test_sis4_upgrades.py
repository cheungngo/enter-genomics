"""Comprehensive ENTER-SIS 4.0 (v0.4.0) upgrade verification suite."""

from __future__ import annotations

import json
import math
import tomllib
from pathlib import Path

import numpy as np
import pytest

import enter_genomics as eg
from enter_cell import (
    CellScoringMethod,
    ClusterVarianceKind,
    compute_gene_universe_certificate,
    donor_clustered_ols,
    leave_one_locus_out_genes,
    paired_donor_contrast,
)
from enter_mr.identification import (
    DrugTargetProxyContract,
    DrugTargetProxyKind,
    MediationCompatibilityCertificate,
    issue_mvmr_identification_certificate,
    ld_aware_anderson_rubin_test,
)
from enter_spatial import (
    PERMUTATION_BUDGETS,
    SpatialAbsenceReason,
    SpatialCoverageCertificate,
    audit_neuropathology_bridge,
    classify_spatial_feature_status,
    layer_restricted_permutation_test,
    minimum_empirical_p,
)
from enter_twas.reconciliation import (
    ReconciliationOutcome,
    compute_twas_z,
    reconcile_twas_statistic,
)

ROOT = Path(__file__).resolve().parents[2]


def test_version_and_metadata_synchronization() -> None:
    assert eg.__version__ == "0.4.0"
    assert eg.ENTER_SIS_VERSION == "4.0"
    assert eg.BAR_INCREMENT == 0

    with (ROOT / "pyproject.toml").open("rb") as fh:
        pyproj = tomllib.load(fh)
    with (ROOT / "compatibility.toml").open("rb") as fh:
        compat = tomllib.load(fh)
    with (ROOT / "registries/packages.toml").open("rb") as fh:
        reg_pkgs = tomllib.load(fh)

    assert pyproj["project"]["version"] == "0.4.0"
    assert compat["platform"]["version"] == "0.4.0"
    assert compat["platform"]["scientific_interface_target"] == "ENTER-SIS-4.0"
    assert reg_pkgs["platform"]["version"] == "0.4.0"
    assert len(compat["components"]) == len(reg_pkgs["components"]) == 11
    assert 'version: "0.4.0"' in (ROOT / "CITATION.cff").read_text(encoding="utf-8")


def test_method_execution_certificate_enforces_truthful_identity() -> None:
    cert = eg.issue_execution_certificate(
        requested_method="SUSIE_RSS",
        executed_method="PY_IBSS_FIXED_Z_PRIOR",
        implementation_kind=eg.ImplementationKind.CUSTOM_APPROXIMATION,
        implementation_version="1.0.0",
        reference_method="susieR::susie_rss",
        inputs={"n_snps": 1200},
        parameters={"L": 10},
        code_identity="ibss_local",
        fallback_used=True,
        fallback_reason="R_SUSIER_UNAVAILABLE",
    )
    assert cert.claim_ceiling == "EXPLORATORY_ONLY"
    assert cert.bar_increment == 0

    with pytest.raises(eg.ScientificInvariantError):
        eg.require_truthful_method_identity(cert, claimed_backend_label="susieR::susie_rss")


def test_phenotype_compatibility_and_maf_neq_eaf() -> None:
    contract = eg.PhenotypeCompatibilityContract(
        phenotype_a="EUR_lifespan",
        unit_a="log_HR_parental",
        phenotype_b="EAS_pulse_pressure",
        unit_b="sd_mmHg",
        compatibility=eg.PhenotypeCompatibility.RELATED_PHENOTYPE,
        rationale="Non-interchangeable units.",
    )
    assert not contract.meta_analysis_permitted
    with pytest.raises(eg.ScientificInvariantError):
        eg.require_comparable_for_meta_analysis(contract)

    rec_unknown = eg.AlleleFrequencyRecord(
        effect_allele="A",
        other_allele="G",
        effect_allele_frequency=eg.Lifted.missing(eg.MissingReason.INPUT_MISSING, detail="absent"),
        minor_allele_frequency=eg.Lifted.observed(0.22),
        minor_allele_identity=None,
    )
    assert rec_unknown.resolve_eaf().is_missing

    rec_known = eg.AlleleFrequencyRecord(
        effect_allele="A",
        other_allele="G",
        effect_allele_frequency=eg.Lifted.missing(eg.MissingReason.INPUT_MISSING, detail="absent"),
        minor_allele_frequency=eg.Lifted.observed(0.22),
        minor_allele_identity="G",
    )
    assert math.isclose(rec_known.resolve_eaf().unwrap(), 0.78, rel_tol=1e-9)


def test_evidence_independence_graph_prevents_false_cohort_counts() -> None:
    g = eg.EvidenceIndependenceGraph()
    g.add_dataset(eg.DatasetNode("timmers", "EUR", "UKB_LifeGen", "lifespan"))
    g.add_dataset(eg.DatasetNode("zenin", "EUR", "UKB", "healthspan"))
    g.add_dataset(eg.DatasetNode("mvage", "EUR", "Composite", "mvAge", is_composite=True))
    g.add_relation("timmers", "mvage", eg.DependenceRelation.DERIVED_FROM)
    g.add_relation("zenin", "mvage", eg.DependenceRelation.DERIVED_FROM)

    eur = g.summarize_ancestry("EUR")
    assert eur["association_datasets"] == 3
    assert eur["independent_participant_sets"] == "UNKNOWN"
    assert eur["known_composite_dependencies"] == "PRESENT"

    g.add_dataset(eg.DatasetNode("bbj_mi", "EAS", "BioBank_Japan", "MI"))
    g.add_dataset(eg.DatasetNode("bbj_pp", "EAS", "BioBank_Japan", "PulsePressure"))
    g.add_relation("bbj_mi", "bbj_pp", eg.DependenceRelation.SHARED_CONTROLS)
    eas = g.summarize_ancestry("EAS")
    assert eas["biobank_sources"] == 1
    assert eas["shared_control_dependence"] == "PRESENT"
    assert eas["independent_participant_sets"] == "UNKNOWN"


def test_acquisition_state_machine_and_geo_gse220442() -> None:
    html_res = eg.verify_downloaded_artifact(
        dataset_id="geo_test",
        accession="GSE220442",
        raw_bytes=b"<!DOCTYPE html><html><title>404 Not Found</title></html>",
    )
    assert html_res.state == eg.AcquisitionState.FAILED
    assert html_res.failure_code == eg.AcquisitionFailureCode.HTML_ERROR_DOCUMENT

    build_res = eg.verify_downloaded_artifact(
        dataset_id="gwas_test",
        accession="TEST01",
        raw_bytes=b"rsid\tbeta\nrs1\t0.1\n",
        expected_build="GRCh38",
        observed_build="GRCh37",
    )
    assert build_res.failure_code == eg.AcquisitionFailureCode.WRONG_GENOME_BUILD

    geo = eg.resolve_geo_supplementary_files("GSE220442")
    assert "GSE220442_counts_and_images.tar.gz" in geo["supplementary_files"]
    assert "GSE220442_metadata.csv.gz" in geo["supplementary_files"]


def test_twas_reconciliation_cauchy_schwarz_bound() -> None:
    # Counterexample from plan Section 4.2: z=(4,4), w=(1,1), R=I -> Z_TWAS = 5.657 > 4
    z = [4.0, 4.0]
    w = [1.0, 1.0]
    R = np.eye(2)
    z_twas = compute_twas_z(w, z, R)
    assert math.isclose(z_twas, 8.0 / math.sqrt(2.0), rel_tol=1e-9)

    res = reconcile_twas_statistic(reported_z=z_twas, weights=w, z_snps=z, R=R)
    assert res.outcome == ReconciliationOutcome.MULTISNP_ATTAINABLE
    assert res.attainable_bound is not None and res.attainable_bound >= z_twas - 1e-6

    single_bad = reconcile_twas_statistic(reported_z=8.03, weights=[1.0], z_snps=[1.57], R=np.eye(1))
    assert single_bad.outcome == ReconciliationOutcome.SINGLE_SNP_INCONSISTENCY


def test_cross_ancestry_determinism_signed_ld_and_correlated_stouffer() -> None:
    v1 = eg.CanonicalOrderedVariant("rs2", 7, 106800000, "A", "G")
    v2 = eg.CanonicalOrderedVariant("rs1", 7, 106700000, "C", "T")
    s1, d1 = eg.deterministic_shared_variants([v1, v2], [v2, v1])
    s2, d2 = eg.deterministic_shared_variants([v2, v1], [v1, v2])
    assert d1 == d2
    assert [v.rsid for v in s1] == ["rs1", "rs2"]

    R = np.array([[1.0, 0.6], [0.6, 1.0]])
    R_flip = eg.align_signed_ld_matrix(R, [1, -1])
    assert math.isclose(R_flip[0, 1], -0.6, rel_tol=1e-9)

    z_indep = eg.correlated_composite_stouffer([3.0, 3.0], [1.0, 1.0], np.eye(2)).unwrap()
    z_corr = eg.correlated_composite_stouffer([3.0, 3.0], [1.0, 1.0], np.array([[1.0, 0.8], [0.8, 1.0]])).unwrap()
    assert z_corr < z_indep


def test_molecular_resolution_7q22_ccdc71l_vs_prkar2b() -> None:
    B_collinear = np.array([[0.40, 0.39], [0.20, 0.195], [-0.30, -0.292]])
    res = eg.resolve_competing_coloc_candidates(
        locus="7q22.3",
        candidate_pp_h4={"CCDC71L": 0.9933, "PRKAR2B": 0.9908},
        lead_eqtl_variants={"CCDC71L": "rs12705390", "PRKAR2B": "rs12705390"},
        B_x=B_collinear,
    )
    assert res.shared_signal_supported is True
    assert res.unique_gene_identified is False
    assert res.resolution_state == eg.MolecularResolutionState.GENE_AMBIGUOUS
    cert = res.to_resolution_certificate()
    assert cert["resolution"]["unique_molecular_gene"] == "unresolved"
    assert cert["bar_increment"] == 0


def test_mr_identification_glp1r_underidentified_and_ld_ar() -> None:
    cert = issue_mvmr_identification_certificate(
        exposure_label="FG_PROXY_CONDITIONAL_ON_BMI_AND_FI",
        conditional_f_by_exposure={"FG_proxy": 38.86, "BMI": 4.78, "Fasting_insulin": 1.79},
        raw_mediation_proportion=0.42,
    )
    assert cert.conditional_strength == "FAILED"
    assert cert.residual_mechanism_status == "RESIDUAL_MECHANISM_NOT_IDENTIFIED"
    assert cert.mediation_proportion is None

    ar = ld_aware_anderson_rubin_test(
        beta_y=[0.05, 0.04],
        se_y=[0.02, 0.02],
        beta_x=[0.10, 0.09],
        R=np.array([[1.0, 0.7], [0.7, 1.0]]),
        beta_0=0.0,
    )
    assert ar["ld_adjusted"] is True
    assert 0.0 <= ar["p_value"] <= 1.0

    proxy = DrugTargetProxyContract("GLP1R_cis_FG", DrugTargetProxyKind.BIOMARKER_CALIBRATED_CIS_PROXY, "fasting_glucose", "GLP1R", 250)
    assert not proxy.clinical_equivalence_established
    med = MediationCompatibilityCertificate(True, True, False, False, False, True, False)
    assert not med.mediation_permitted


def test_enter_cell_genuine_cr2_vs_cr1s_and_gene_universe() -> None:
    rng = np.random.default_rng(42)
    donors = ["D1", "D1", "D2", "D2", "D2", "D2", "D3", "D4", "D5", "D5", "D6", "D6"]
    X = np.column_stack([np.ones(len(donors)), rng.normal(size=len(donors))])
    y = 0.5 + 1.2 * X[:, 1] + rng.normal(scale=0.3, size=len(donors))

    r_cr1s = donor_clustered_ols(X, y, donors, variance_kind=ClusterVarianceKind.CR1S)
    r_cr2 = donor_clustered_ols(X, y, donors, variance_kind=ClusterVarianceKind.CR2)
    assert r_cr1s.n_independent_donors == r_cr2.n_independent_donors == 6
    assert not math.isclose(r_cr1s.se[1], r_cr2.se[1], rel_tol=1e-6)

    # Metamorphic check: duplicating one donor's rows never increases n_independent_donors
    X_dup = np.vstack([X, X[:2]])
    y_dup = np.concatenate([y, y[:2]])
    donors_dup = donors + donors[:2]
    r_dup = donor_clustered_ols(X_dup, y_dup, donors_dup, variance_kind=ClusterVarianceKind.CR2)
    assert r_dup.n_independent_donors == 6

    contrast = paired_donor_contrast(
        {"D1": 0.46, "D2": 0.51, "D3": 0.42},
        {"D1": 0.35, "D2": 0.38, "D3": 0.34},
        group_a="Endothelial",
        group_b="Inhibitory",
    )
    assert contrast.mean_delta > 0.0 and contrast.n_paired_donors == 3

    cert = compute_gene_universe_certificate(
        panel_name="Lifespan",
        scoring_method=CellScoringMethod.ENTER_PB_MATCHED_SCORE,
        target_gene_weights={"G1": 3.0, "G2": 1.0, "G3": 1.0},
        assayed_genes=["G1", "G4", "G5"],
    )
    assert math.isclose(cert.weighted_coverage, 0.60, rel_tol=1e-9)

    retained, excluded = leave_one_locus_out_genes(
        {"APOE": ("19", 44905791, 44909393), "TOMM40": ("19", 44891254, 44903689), "NMNAT2": ("1", 183248195, 183418356)},
        chrom="19",
        window_start=44800000,
        window_end=45000000,
    )
    assert set(excluded) == {"APOE", "TOMM40"}
    assert retained == ["NMNAT2"]


def test_enter_spatial_absence_nulls_and_neuropathology_bridge() -> None:
    st = classify_spatial_feature_status("NMNAT2", assay_available=True, panel_features=["GRIN2A", "SST", "PVALB"])
    assert st == SpatialAbsenceReason.FEATURE_NOT_IN_PANEL

    cov = SpatialCoverageCertificate("MERFISH", 1887729, 341595, 27, 69, ("L2/3", "L4", "L5", "L6"), ("WM",), {"NMNAT2": st.value})
    assert cov.selection_audit_required is True
    assert math.isclose(cov.retained_fraction, 341595 / 1887729, rel_tol=1e-6)

    null_res = layer_restricted_permutation_test(
        [1.0, 2.0, 3.0, 1.5, 2.5, 3.5],
        [1.1, 2.1, 2.9, 1.4, 2.6, 3.4],
        ["L2/3", "L2/3", "L2/3", "L5", "L5", "L5"],
        n_permutations=PERMUTATION_BUDGETS["smoke"],
    )
    assert math.isclose(null_res.p_min_resolution, minimum_empirical_p(99), rel_tol=1e-12)

    bridge = audit_neuropathology_bridge(["H20.33.001", "H20.33.002"], ["h20-33-001"], pathology_contributed_to_cps=True)
    assert bridge.n_matched_donors == 1
    assert bridge.independent_pathology_validation is False
    assert bridge.status == "CIRCULAR_NOT_INDEPENDENT_VALIDATION"


def test_claim_compiler_handoffs_ledgers_and_companion_v2() -> None:
    compiled = eg.compile_claim(
        claim_text="CCDC71L is the causal gene responsible for lifespan variation at 7q22.3.",
        requested_level=eg.ClaimLevel.C5_MODEL_CONDITIONAL_CAUSAL,
        supported_evidence=("aortic_eqtl_shared_signal",),
        unresolved_obligations=("CCDC71L_vs_PRKAR2B", "exclusion_restriction"),
        permitted_statement="CCDC71L is a prioritized candidate at 7q22.3.",
        prohibited_statement="CCDC71L is the proven causal mediator of human longevity.",
    )
    assert compiled.status == eg.ClaimStatus.BLOCKED

    with pytest.raises(eg.ScientificInvariantError):
        eg.audit_handoff_payload({"high_cps_contraindicated_unbuffered_arm1": True})

    # Zero hardcoded PASS on SevenLedgerSuite
    ledgers = eg.SevenLedgerSuite()
    assert ledgers.ledger_statuses()["L1"] == eg.LedgerStatus.NOT_RUN.value
    assert eg.evaluate_ledger_status(prerequisites_verified=False, checks_executed=True) == eg.LedgerStatus.BLOCKED

    # Companion 2.0 hard study filter
    comp = eg.build_study_083_companion()
    only_a = comp.ask_grounded("NMNAT2", selected_studies=["083DvA"])
    assert only_a["n_evidence_records"] == 1
    assert all(s["study_id"] == "083DvA" for s in only_a["statements"])

    close_attempt = comp.close_problem("083-P02")
    assert close_attempt["closed"] is False

    # Study 083 manifest present
    fam = json.loads((ROOT / "studies/083_longevity/study_family.json").read_text(encoding="utf-8"))
    assert fam["platform_version"] == "0.4.0"
    assert fam["bar_increment"] == 0
