"""ENTER-RESOLVE mandatory abstract regression fixtures (RES-B001..RES-B018), metamorphic & CLI tests."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from enter_coloc.experimental.cascade_opera import (
    CascadeCompatibilityStatus,
    ConfigurationStatus,
    LayerAvailabilityState,
    LayerRecord,
    MultiLayerEvidence,
)
from enter_core.observation import (
    ComparisonScope,
    ProjectionLossWitness,
    ResolutionAssessment,
    ResolutionStatus,
    TransferAssumption,
    assess_design_geometry,
    assess_linear_target_estimability,
)
from enter_fmap.contracts.identification import EquivalenceKind, EquivalenceWitness
from enter_fmap.provenance.records import count_independent_evidence
from enter_fmap.resolution import (
    ResolutionClass,
    compare_identified_sets,
    verify_original_membership_preserved,
)
from enter_genomics.cli.main import main as cli_main
from enter_genomics.companion.companion import render_resolve_report
from enter_genomics.contracts.resolution import ResolutionEvidenceV1, validate_resolution_evidence_dict
from enter_genomics.experimental.meta_analysis import (
    DesignAssessmentStatus,
    MetaDesignAssessment,
    assess_meta_regression_design,
)
from enter_genomics.research_registry import (
    load_manuscript_lineage,
    load_proof_obligations,
    load_research_programs,
    verify_research_registries,
)
from enter_mr.experimental.meta_evidence import validate_meta_evidence_for_mr
from enter_twas.experimental.fibre_isotwas import (
    FibreIsoTWASAssessment,
    IsoformEquivalenceRecord,
    IsoformResolutionStatus,
    MultiplicityAssessment,
    SupportEquivalenceKind,
)

ROOT = Path(__file__).resolve().parents[2]


def test_research_registries_and_25_manuscripts() -> None:
    res = verify_research_registries(ROOT)
    assert res["ok"] is True, res
    assert res["program_count"] >= 5
    assert res["manuscript_count"] >= 25
    assert res["obligation_count"] >= 32
    assert res["invariant_count"] >= 24
    for p in load_research_programs(ROOT):
        assert p["executable_estimator"] is False
        assert p["promotable"] is False
        assert p["bar_increment"] == 0


def test_res_b001_to_b006_fibres_equivalence_and_missingness() -> None:
    # RES-B001: Equal aggregate y = x1 + x2 = 4, different components (1,3), (2,2), (3,1)
    A = [[1.0, 1.0]]
    assert assess_linear_target_estimability(A, [1.0, 1.0])["estimable"] is True
    assert assess_linear_target_estimability(A, [1.0, 0.0])["estimable"] is False
    plw = ProjectionLossWitness(
        witness_id="PLW-001",
        projection_id="SUM-2",
        distinct_fine_states=("(1,3)", "(2,2)", "(3,1)"),
        identical_coarse_observation="y=4",
        target_differs=True,
    )
    assert plw.target_differs is True

    # RES-B002 & RES-B003: Original membership preserved; shared support != equivalence
    mem = verify_original_membership_preserved(["iso1", "iso2"], ["iso1", "iso2"])
    assert mem["preserved"] is True
    with pytest.raises(ValueError):
        IsoformEquivalenceRecord(
            record_id="EQ-SUP",
            gene_id="G1",
            original_isoform_ids=("iso1", "iso2"),
            equivalence_kind=SupportEquivalenceKind.IDENTICAL_SUPPORT,
            unresolved_attribution=False,
        )

    # RES-B004: Non-transitive approximate similarity
    with pytest.raises(Exception):
        EquivalenceWitness(
            witness_id="W-APPROX",
            kind=EquivalenceKind.APPROXIMATE_SIMILARITY,
            original_members=("A", "B", "C"),
            representation_scope="abstract",
            transitivity_assumed=True,
        )

    # RES-B005: Missing observation cannot substitute numerical zero or exclusion
    with pytest.raises(ValueError):
        LayerRecord("pQTL", LayerAvailabilityState.NOT_MEASURED, exclusion_claimed=True)
    with pytest.raises(ValueError):
        LayerRecord("pQTL", LayerAvailabilityState.NOT_MEASURED, observed_signal=False)

    # RES-B006: Added representation without new information -> EQUIVALENT_RESOLUTION
    cmp = compare_identified_sets(
        target_id="g_x1",
        coarse_observation_id="obs_coarse",
        fine_observation_id="obs_fine_redundant",
        coarse_identified_set=["(1,3)", "(2,2)", "(3,1)"],
        fine_identified_set=["(1,3)", "(2,2)", "(3,1)"],
    )
    assert cmp.resolution_class is ResolutionClass.EQUIVALENT_RESOLUTION


def test_res_b007_to_b013_cascade_design_and_transfer_guards() -> None:
    # RES-B007 & RES-B008: Multiple compatible structures & non-rejected diagnostic != equivalence proof
    ev = MultiLayerEvidence(
        evidence_id="COP-B007",
        layers=(
            LayerRecord("L1", LayerAvailabilityState.OBSERVED, observed_signal=True),
            LayerRecord("L2", LayerAvailabilityState.NOT_MEASURED),
        ),
        configuration_status=ConfigurationStatus.NON_UNIQUE_CLOSURE,
        compatibility_status=CascadeCompatibilityStatus.MULTIPLE_STRUCTURES_COMPATIBLE,
        compatible_explanations=("H1:A->B->C", "H2:A->B,A->C"),
    )
    assert ev.ordering_identified is False
    with pytest.raises(ValueError):
        MultiLayerEvidence(
            evidence_id="COP-B008",
            layers=(LayerRecord("L1", LayerAvailabilityState.OBSERVED, observed_signal=True),),
            configuration_status=ConfigurationStatus.COMPLETE_CONFIGURATION,
            compatibility_status=CascadeCompatibilityStatus.SERIAL_COMPATIBLE,
            compatible_explanations=("H1",),
            heidi_non_rejection_treated_as_equivalence_proof=True,
        )

    # RES-B009 & RES-B010: Identical design columns [[1,1],[2,2],[3,3]]
    X = [[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]]
    md_sep = assess_meta_regression_design("MD-SEP", X, [1.0, 0.0])
    assert md_sep.numerical_status is DesignAssessmentStatus.RANK_DEFICIENT
    assert md_sep.statistical_status is DesignAssessmentStatus.TARGET_NOT_ESTIMABLE
    assert md_sep.estimable is False

    md_sum = assess_meta_regression_design("MD-SUM", X, [1.0, 1.0])
    assert md_sum.numerical_status is DesignAssessmentStatus.RANK_DEFICIENT
    assert md_sum.statistical_status is DesignAssessmentStatus.TARGET_ESTIMABLE
    assert md_sum.estimable is True

    # RES-B011: Discrepancy definition required in ComparisonScope
    with pytest.raises(ValueError):
        ComparisonScope("S1", "T1", "C1", "F1", discrepancy_definition="")

    # RES-B012: Unsupported / unconditional directional transfer rejected
    with pytest.raises(ValueError):
        TransferAssumption("TR-BAD", "AFR", "EUR", ("design_assumption",), unconditional_hierarchy_claimed=True)
    with pytest.raises(ValueError):
        TransferAssumption("TR-EMPTY", "AFR", "EUR", ())

    # Meta-regression cannot become an MR instrument (RES-INV-014)
    with pytest.raises(ValueError):
        validate_meta_evidence_for_mr({"source_kind": "margin_mega"})


def test_res_b014_to_b018_replication_quarantine_witnesses_and_cli(capsys: pytest.CaptureFixture[str]) -> None:
    # RES-B014: Repeated dataset identity does not increase independent evidence count
    assert count_independent_evidence(["DS1", "DS1", "DS1"])["independent_source_count"] == 1

    # RES-B015 & RES-B017: Experimental promotion & missing execution witnesses rejected
    bad_payload = json.loads((ROOT / "studies/resolve_abstract/evidence.json").read_text(encoding="utf-8"))
    bad_payload["governance"]["promotable"] = True
    bad_payload["certification"]["certified_claims"] = ["CLAIM-1"]
    val = validate_resolution_evidence_dict(bad_payload)
    assert val["valid"] is False
    assert len(val["errors"]) >= 2

    # Valid abstract fixture passes validation & offline report
    good_path = ROOT / "studies/resolve_abstract/evidence.json"
    assert cli_main(["resolve", "validate", str(good_path)]) == 0
    out_val = json.loads(capsys.readouterr().out)
    assert out_val["valid"] is True

    assert cli_main(["research", "verify", "--all"]) == 0
    out_ver = json.loads(capsys.readouterr().out)
    assert out_ver["ok"] is True

    assert cli_main(["research", "list"]) == 0
    out_list = json.loads(capsys.readouterr().out)
    assert len(out_list["programs"]) >= 5

    assert cli_main(["research", "lineage", "RESOLVE-R2"]) == 0
    out_lin = json.loads(capsys.readouterr().out)
    assert out_lin["distinct_manuscript_count"] == 8

    assert cli_main(["resolve", "report", str(good_path), "--offline", "--mode", "grounded"]) == 0
    rep_text = capsys.readouterr().out
    assert "BAR_INCREMENT = 0" in rep_text
    assert "RESOLVE-R2" in rep_text

    plain_text = render_resolve_report(json.loads(good_path.read_text(encoding="utf-8")), mode="plain")
    assert "more than one explanation" in plain_text


def test_res_b016_guards_active_under_python_O() -> None:
    code = "; ".join([
        "from enter_core.observation import ResolutionAssessment, ResolutionStatus",
        "try: ResolutionAssessment('t', 'c', 'f', ResolutionStatus.STRICT_REFINEMENT, witness_ids=()); raise SystemExit(1)",
        "except ValueError: raise SystemExit(0)",
    ])
    # Use multi-line script via stdin-free exec
    script = (
        "from enter_core.observation import ResolutionAssessment, ResolutionStatus\n"
        "try:\n"
        "    ResolutionAssessment('t', 'c', 'f', ResolutionStatus.STRICT_REFINEMENT, witness_ids=())\n"
        "    raise SystemExit(1)\n"
        "except ValueError:\n"
        "    raise SystemExit(0)\n"
    )
    env_path = ":".join([
        str(ROOT / "src"),
        str(ROOT / "packages/enter-core/src"),
        str(ROOT / "packages/enter-fmap/src"),
    ])
    res = subprocess.run([sys.executable, "-O", "-c", script], env={"PYTHONPATH": env_path}, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
