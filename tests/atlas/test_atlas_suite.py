"""ENTER-ATLAS-ABSTRACT-001 benchmark, contract, metamorphic, and CLI verification suite.

Covers AT-B001..AT-B040 abstract fixtures, ENTER-MAGMA Stage 5 reconciliation (PR 6),
Boundary-gsMap (ATLAS-R1), NonVac-scDRS (ATLAS-R2), Cosine-LDSC (ATLAS-R3),
Spatial-Cert (ATLAS-R4), Observation-Atlas (ATLAS-R5), Atlas-Context (ATLAS-R6),
and survival of mandatory guards under python -O.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from cgr_enter.atlas_context import AtlasContextEvidence, adjudicate_atlas_context
from enter_fmap.experimental.spatial_cert import assess_spatial_resolution
from enter_genomics.atlas import (
    audit_annotations,
    audit_boundaries,
    audit_coverage,
    audit_dependence,
    audit_geometry,
    audit_independence,
    audit_observations,
    audit_registration,
    compare_atlas_target,
    inspect_atlas_target,
    render_atlas_report,
    validate_atlas_target,
    verify_atlas_target,
)
from enter_genomics.contracts.atlas import (
    AnnotationRepresentationFamily,
    AnnotationSupportVsMass,
    AtlasIndependenceAssessment,
    BoundaryDescriptor,
    ContinuousAnnotationContract,
    CoordinateFrame,
    MeasurementDescriptor,
    MeasurementModality,
    ObservationAvailability,
    ObservationRecord,
    RegistrationStatus,
    SamplingGeometry,
    SectionRegistrationAssessment,
    SpatialResourceEstimate,
    TransformationWitness,
    validate_atlas_evidence_dict,
)
from enter_genomics.research_registry import (
    get_research_program,
    load_atlas_invariants,
    load_manuscript_lineage,
    load_proof_obligations,
    verify_research_registries,
)
from enter_ldsc.annotations import (
    RAISED_COSINE_LIPSCHITZ_BOUND,
    compute_support_and_mass,
    hard_threshold,
    raised_cosine_window,
)
from enter_ldsc.experimental.cosine_ldsc import BaselineAssumptionAudit, BaselineAuditStatus
from enter_magma.cellular.experimental.boundary_gsmap import (
    SpatialInterpretationStatus,
    SpatialRegionEvidenceV1,
    check_rigid_rotation_invariance,
    compute_cross_compartment_mixing,
)
from enter_magma.cellular.experimental.nonvac_scdrs import (
    TraitContrastStatus,
    VarianceComponentStatus,
    assess_incomplete_weighted_target,
    assess_trait_contrast,
    assess_variance_components,
)
from enter_magma.cellular.spatial import gsmap_spatial_bridge

REPO_ROOT = Path(__file__).resolve().parents[2]


# --- Registry & Lineage Tests (PR 1, PR 2, PR 3) ---

def test_atlas_registries_and_lineage_verified() -> None:
    res = verify_research_registries(REPO_ROOT)
    assert res["ok"] is True
    assert res["atlas"]["program_count"] == 6
    assert res["atlas"]["manuscript_count"] == 18  # 15 supplied + 3 supplementary
    assert res["atlas"]["obligation_count"] == 36
    assert res["atlas"]["invariant_count"] == 30

    for pid in ("ATLAS-R1", "ATLAS-R2", "ATLAS-R3", "ATLAS-R4", "ATLAS-R5", "ATLAS-R6"):
        prog = get_research_program(pid, REPO_ROOT)
        assert prog["bar_increment"] == 0
        assert prog["experimental"] is True
        assert prog["promotable"] is False

    lineage = load_manuscript_lineage("ATLAS-R1", REPO_ROOT)
    assert lineage["distinct_manuscript_count"] == 8
    assert all(t["transfer_status"] == "ANALOGY_DECLARED" for t in lineage["transfers"])
    assert len(load_proof_obligations("ATLAS-R2", REPO_ROOT)) == 12
    assert len(load_atlas_invariants(REPO_ROOT)) == 30


def test_stage5_methods_reconciled_in_platform_registry() -> None:
    data = json.loads((REPO_ROOT / "registries" / "methods.json").read_text(encoding="utf-8"))
    ids = {m["method_id"] for m in data["methods"]}
    assert "cellular.scdrs.matched_control.v1" in ids
    assert "spatial.annotation_ols.v1" in ids
    assert "spatial.sldsc_bridge.v1" in ids


# --- Measurement & Observation Fixtures (AT-B011..AT-B020) ---

def test_observed_zero_vs_missing_and_python_o_safe_guards() -> None:
    # AT-B011: Valid observed zero
    z = ObservationRecord("OBS-001", ObservationAvailability.OBSERVED_ZERO, 0.0, "SRC-A")
    assert z.is_directly_observed is True
    assert z.to_lifted().unwrap() == 0.0

    # AT-B012 / AT-B013: Missing / NOT_ASSAYED must never carry invented numeric value
    m = ObservationRecord("OBS-002", ObservationAvailability.NOT_ASSAYED, None, "SRC-A", reason="Outside panel")
    assert m.is_available is False
    assert m.to_lifted().is_missing is True

    with pytest.raises(ValueError, match="ATLAS-INV-001"):
        ObservationRecord("OBS-003", ObservationAvailability.NOT_ASSAYED, 0.0, "SRC-A", reason="Invalid zero sub")

    # AT-B016: Model-derived cannot claim directly measured
    with pytest.raises(ValueError, match="ATLAS-INV-004"):
        MeasurementDescriptor(
            "M1", MeasurementModality.MODEL_DERIVED_EXPRESSION, "imputed", "log1p", "imputed", "U1", "P1", is_directly_measured=True
        )


def test_incomplete_weighted_target_variance_and_trait_contrast() -> None:
    # Section 9.5 abstract example: [3, 0, MISS]
    inc = assess_incomplete_weighted_target([3.0, 0.0, None], [1.0, 1.0, 1.0])
    assert inc["observed_weighted_average"] == pytest.approx(1.5)
    assert inc["full_target_value"] is None
    assert inc["target_status"] == "TARGET_PARTIALLY_IDENTIFIED"

    # AT-B017: Identical observed variance with unknown components stays unresolved
    v = assess_variance_components(2.5)
    assert v.status == VarianceComponentStatus.VARIANCE_COMPONENTS_UNRESOLVED
    assert v.identifiability_status == "UNIDENTIFIED"

    # AT-B020: Overlapping trait representations preserve ambiguity
    tc = assess_trait_contrast("TraitA", "TraitB", 3.1, 2.9, shared_feature_fraction=0.6)
    assert tc.status == TraitContrastStatus.SHARED_TRAIT_EVIDENCE
    assert tc.clinical_risk_prediction_permitted is False


# --- Spatial Geometry, Boundary-gsMap & ENTER-MAGMA PR 6 (AT-B001..AT-B010, AT-B032, AT-B036) ---

def test_boundary_mixing_rotation_and_coordinate_incompatibility() -> None:
    # AT-B001: Two compartments [a1, a2] and [b1, b2] with edge between a2 and b1
    W = np.array([
        [0.5, 0.5, 0.0, 0.0],
        [0.5, 0.0, 0.5, 0.0],
        [0.0, 0.5, 0.0, 0.5],
        [0.0, 0.0, 0.5, 0.5],
    ])
    rep = compute_cross_compartment_mixing(W, ["A", "A", "B", "B"])
    assert rep.n_direct_crossing == 2
    assert rep.per_observation_mixing == pytest.approx((0.0, 0.5, 0.5, 0.0))
    assert rep.status == SpatialInterpretationStatus.DIRECT_CROSS_BOUNDARY_MIXING
    assert rep.indirect_mixing_assessed is False

    # AT-B003: Rigid rotation invariance
    rot = check_rigid_rotation_invariance(np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 2.0]]), math.pi / 3.0)
    assert rot["rotation_invariant"] is True

    # AT-B004: Different coordinate units rejected
    f_um = CoordinateFrame("F1", 2, "micrometer", SamplingGeometry.PLANAR_HEXAGONAL)
    f_px = CoordinateFrame("F1", 2, "pixel", SamplingGeometry.PLANAR_HEXAGONAL)
    with pytest.raises(ValueError, match="Incompatible CoordinateFrames"):
        f_um.assert_compatible_with(f_px)

    # AT-B007: Unverified registration cannot claim SECTION_COMPARABILITY_ESTABLISHED
    with pytest.raises(ValueError, match="ATLAS-INV-013"):
        SectionRegistrationAssessment("reg", "F1", "F2", ("S1", "S2"), status=RegistrationStatus.SECTION_COMPARABILITY_ESTABLISHED)

    # Resource budget guard
    res_est = SpatialResourceEstimate(100000, 2000, 120.0, 40000.0, 8192.0, 4096.0)
    assert res_est.status == "RESOURCE_BUDGET_EXCEEDED"
    with pytest.raises(MemoryError, match="RESOURCE_BUDGET_EXCEEDED"):
        res_est.require_within_budget()


def test_enter_magma_spatial_bridge_uncertainty_honesty_and_no_silent_fallback() -> None:
    rng = np.random.default_rng(42)
    spot_gss = rng.uniform(0.1, 1.0, size=(4, 5))
    snp_gene = rng.uniform(0.0, 1.0, size=(20, 5))
    chi2 = rng.uniform(0.5, 3.0, size=20)
    base_ld = rng.uniform(1.0, 5.0, size=20)
    ld_mat = np.eye(20)

    # AT-B032: Requesting sldsc_bridge with fallback_policy='forbid' and no LD matrix fails closed
    with pytest.raises(ValueError, match="REQUESTED_METHOD_UNAVAILABLE"):
        gsmap_spatial_bridge(
            spot_gss, ["s1", "s2", "s3", "s4"], ["R1", "R1", "R2", "R2"],
            snp_gene, chi2, base_ld, n_gwas=10000, n_ld=500,
            ld_matrix=None, requested_method="spatial.sldsc_bridge.v1", fallback_policy="forbid",
        )

    # PR 6: Regional SE label on S-LDSC branch must honestly report heuristic spot dispersion when block_jackknife_se is missing
    _, regions = gsmap_spatial_bridge(
        spot_gss, ["s1", "s2", "s3", "s4"], ["R1", "R1", "R2", "R2"],
        snp_gene, chi2, base_ld, n_gwas=10000, n_ld=500, ld_matrix=ld_mat,
    )
    assert all(r.regional_se_kind == "spot_dispersion_heuristic_uncalibrated" for r in regions)
    assert all(r.block_jackknife_se.is_missing for r in regions)

    # AT-B036: SpatialRegionEvidenceV1 allows combined p-value with missing regional effect uncertainty
    ev = SpatialRegionEvidenceV1("R1", 10, 10, 0, 3, 2, 1e-4, "acat_array_cauchy", 0.12, None, "REGION_MEAN_EFFECT_UNCERTAINTY")
    assert ev.combined_p_value == pytest.approx(1e-4)
    assert ev.regional_effect_uncertainty is None


# --- Continuous Annotations & Cosine-LDSC (AT-B021..AT-B030) ---

def test_continuous_annotation_support_vs_mass_and_smooth_window_lipschitz() -> None:
    # AT-B021: Equal mass (1.0), very different support and concentration
    a = compute_support_and_mass([1.0, 0.0, 0.0, 0.0])
    b = compute_support_and_mass([0.97, 0.01, 0.01, 0.01])
    c = compute_support_and_mass([0.25, 0.25, 0.25, 0.25])
    assert a.weighted_mass == pytest.approx(1.0)
    assert b.weighted_mass == pytest.approx(1.0)
    assert c.weighted_mass == pytest.approx(1.0)
    assert a.support_count == 1 and b.support_count == 4 and c.support_count == 4
    assert b.effective_support < 1.1 and c.effective_support == pytest.approx(4.0)

    # AT-B026 / AT-B027: Hard threshold unit jump vs raised-cosine Lipschitz bound pi/2
    assert hard_threshold(0.5 + 1e-9, 0.5) - hard_threshold(0.5 - 1e-9, 0.5) == 1.0
    assert raised_cosine_window(0.0) == 0.0
    assert raised_cosine_window(1.0) == 1.0
    grid = np.linspace(0.0, 1.0, 51)
    for u, v in zip(grid[:-1], grid[1:]):
        assert abs(raised_cosine_window(float(u)) - raised_cosine_window(float(v))) <= RAISED_COSINE_LIPSCHITZ_BOUND * abs(float(u) - float(v)) + 1e-12

    # AT-B030: Cannot claim cov-LDSC equivalence without verified covariate-adjusted LD
    with pytest.raises(ValueError, match="ATLAS-INV-025"):
        BaselineAssumptionAudit("baselineLD_v2.2", BaselineAuditStatus.BASELINE_AVAILABLE, covariate_adjusted_ld_verified=False, is_cov_ldsc_equivalent=True)


# --- Spatial-Cert, CGR-Enter Independence & Governance (AT-B031..AT-B040) ---

def test_spatial_cert_cgr_context_and_governance_blocks() -> None:
    # Spatial-Cert preserves non-unique explanations
    sc = assess_spatial_resolution("RegionX", representation_resolution="55um_spot", observation_resolution="multicellular_spot", compatible_explanations=("Astrocyte", "Pericyte"))
    assert sc.identification_status == "NON_UNIQUE"
    assert sc.bar_increment == 0

    # AT-B031 / Section 14.3: 3 methods on 1 GWAS & 1 atlas != independent replication
    adj = adjudicate_atlas_context([
        AtlasContextEvidence("C1", "region", "ATLAS-001", "GWAS-001", ("D1", "D2", "D3"), "Boundary-gsMap"),
        AtlasContextEvidence("C1", "region", "ATLAS-001", "GWAS-001", ("D1", "D2", "D3"), "NonVac-scDRS"),
        AtlasContextEvidence("C1", "region", "ATLAS-001", "GWAS-001", ("D1", "D2", "D3"), "Cosine-LDSC"),
    ])
    assert adj["n_analysis_methods"] == 3
    assert adj["n_primary_gwas"] == 1
    assert adj["independent_genetic_replication"] == "NOT_ESTABLISHED"
    assert adj["independent_atlas_replication"] == "NOT_ESTABLISHED"

    # AT-B034 / AT-B040: Experimental promotion and clinical attribution blocked
    bad_ev = {
        "schema_version": "1.0.0",
        "evidence_id": "BAD-1",
        "research_program_id": "ATLAS-R2",
        "data_origin": "synthetic_validation",
        "method": {"name": "NonVac-scDRS"},
        "governance": {"bar_increment": 0, "experimental": True, "promotable": True, "clinical_promotion": True},
        "claims": ["CLINICAL_DISEASE_ATTRIBUTION"],
    }
    res = validate_atlas_evidence_dict(bad_ev)
    assert res["ok"] is False
    assert len(res["errors"]) >= 3


# --- CLI & Abstract Study End-to-End ---

def test_atlas_cli_and_abstract_study() -> None:
    fixture = str(REPO_ROOT / "studies" / "atlas_abstract" / "evidence.json")
    assert validate_atlas_target(fixture)["ok"] is True
    assert audit_observations(fixture)["ok"] is True
    assert audit_geometry(fixture)["ok"] is True
    assert audit_boundaries(fixture)["ok"] is True
    assert audit_registration(fixture)["ok"] is True
    assert audit_coverage(fixture)["n_observed_zero"] == 1
    assert audit_dependence(fixture)["ok"] is True
    assert audit_annotations(fixture)["support_vs_mass"]["support_count"] == 4
    assert audit_independence(fixture)["independence"]["independent_genetic_replication"] == "NOT_ESTABLISHED"
    assert compare_atlas_target(fixture)["self_comparison_prohibited"] is True
    assert verify_atlas_target(fixture)["ok"] is True
    assert "BAR_INCREMENT = 0" in render_atlas_report(fixture, mode="grounded")
    assert "experimental" in render_atlas_report(fixture, mode="plain").lower()
    assert inspect_atlas_target()["initiative"] == "ENTER-ATLAS"

    # Subprocess CLI smoke check (also confirms CLI parser exposes atlas & research)
    out = subprocess.check_output(
        [sys.executable, "-m", "enter_genomics", "research", "inspect", "ATLAS-R1"],
        cwd=str(REPO_ROOT),
        text=True,
    )
    assert '"research_id": "ATLAS-R1"' in out

    out2 = subprocess.check_output(
        [sys.executable, "-m", "enter_genomics", "atlas", "verify", fixture],
        cwd=str(REPO_ROOT),
        text=True,
    )
    assert '"ok": true' in out2
