"""P0 integrity, governance, and metamorphic tests covering EG-901..912, EG-801..806, EG-821, EG-824, and MT-N01..N30."""

from __future__ import annotations

from pathlib import Path

import pytest

from enter_genomics.contracts import (
    AnnotationOrigin,
    AnnotationSupplyCertificate,
    ConditionStatus,
    DigestScope,
    EngineExecutionRequest,
    ExtendedObservationState,
    FibreAbstentionReason,
    FinalDecision,
    IdentificationState,
    ImplementationKind,
    MROpenConditionsChecklist,
    ObservationState,
    ReportingStatusLabel,
    ScientificResultV3,
    SimultaneousUncertaintyRecord,
    ValidationState,
)
from enter_genomics.evidence import (
    CompetingExplanation,
    ConsensusDecision,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
    adjudicate_competing_explanations,
    evaluate_result_claim_ceiling,
)
from enter_genomics.governance import (
    FormalArtifactRecord,
    FormalVerificationStatus,
    ResearchPromotionBlockedError,
    assert_production_method_allowed,
    compute_effective_verification_tiers,
)
from enter_genomics.workflow.dispatch import MethodIdentityMismatchError, dispatch_engine_task
from enter_genomics.workflow.engine import _axis_state_for_engine, run_study_plan
from enter_genomics.workflow.manifest import compile_plan


def test_eg_901_observed_null_is_not_support() -> None:
    """MT-N01: An observed null or inconclusive result must not automatically become SUPPORTED_WITHIN_MODEL."""
    null_coloc = {
        "task_1": {
            "engine": "enter-coloc",
            "observation_state": "OBSERVED",
            "validation_state": "ANALYTICALLY_VERIFIED",
            "value": {"pp_h4": 0.04, "pp_h1": 0.92},
        }
    }
    assert _axis_state_for_engine("coloc", null_coloc) == "OBSERVED_INCONCLUSIVE"

    contradicted = {
        "task_2": {
            "engine": "enter-twas",
            "observation_state": "OBSERVED",
            "validation_state": "ANALYTICALLY_VERIFIED",
            "value": {"contradicts": True},
        }
    }
    assert _axis_state_for_engine("twas", contradicted) == "CONTRADICTED"


def test_eg_902_deduplication_is_not_verified_independence() -> None:
    """MT-N03 / MT-N04: Unknown-overlap distinct files do not establish verified replication."""
    g = EvidenceGraph()
    g.add_node("ds:A", EvidenceNodeType.DATASET, "A", content_digest="shaA")
    g.add_node("ds:B", EvidenceNodeType.DATASET, "B", content_digest="shaB")
    g.add_node("ds:C", EvidenceNodeType.DATASET, "C", content_digest="shaC")
    summary = g.count_independent_primary_datasets()
    assert summary["declared_dataset_count"] == 3
    assert summary["known_overlap_cluster_count"] == 3
    assert summary["verified_independent_pairs"] == 0
    assert summary["unknown_dependence_pairs"] == 3
    assert summary["verified_replication_count"] == 0
    assert summary["replication_status"] == "NOT_ESTABLISHED"


def test_eg_909_and_910_duplicate_id_and_referential_integrity() -> None:
    g = EvidenceGraph()
    g.add_node("ds:A", EvidenceNodeType.DATASET, "A")
    with pytest.raises(ValueError, match="EG-909"):
        g.add_node("ds:A", EvidenceNodeType.DATASET, "A_dup", allow_overwrite=False)

    g.add_node("ds:B", EvidenceNodeType.DATASET, "B")
    g.add_edge("ds:A", "ds:B", EvidenceEdgeType.VERIFIED_INDEPENDENT)
    g.add_edge("ds:A", "ds:B", EvidenceEdgeType.SHARES_PARTICIPANTS)
    g.add_edge("ds:A", "ds:MISSING", EvidenceEdgeType.READS)
    integrity = g.verify_referential_integrity()
    assert integrity["ok"] is False
    assert len(integrity["missing_endpoints"]) == 1
    assert len(integrity["contradictory_independence_pairs"]) == 1


def test_eg_903_904_905_912_lossless_results_digests_and_ceilings(tmp_path: Path) -> None:
    """MT-N06 / MT-N16 / MT-N24: Multi-task engine preservation, unverified config digest, exhaustive ceiling."""
    # Exhaustive claim ceiling rejects unknown identification states
    assert evaluate_result_claim_ceiling({
        "observation_state": "OBSERVED",
        "identification_state": "UNIDENTIFIED",
    }) == "NO_SCIENTIFIC_CLAIM_UNIDENTIFIED"
    assert evaluate_result_claim_ceiling({
        "observation_state": "OBSERVED",
        "identification_state": "INVENTED_STATE",
    }) == "REFUSE_UNKNOWN_IDENTIFICATION_STATE"
    assert evaluate_result_claim_ceiling({
        "observation_state": "OBSERVED",
        "identification_state": "POINT_IDENTIFIED_UNDER_ASSUMPTIONS",
        "experimental": True,
    }) == "EXPERIMENTAL_INTERPRETATION_ONLY"

    manifest = {
        "schema_version": "1.0",
        "study": {"id": "STUDY-INTEGRITY-01", "mode": "synthetic_validation", "seed": 42},
        "data": {"genome_build": "GRCh38", "datasets": {"gwas_main": {"dataset_id": "gwas_main"}}},
        "analysis": {
            "tasks": [
                {"task_id": "mr_ivw", "engine": "mr", "method_id": "mr.ivw.fixed"},
                {"task_id": "mr_egger", "engine": "mr", "method_id": "mr.egger"},
            ],
        },
    }
    plan = compile_plan(manifest)
    res = run_study_plan(plan, tmp_path / "out")
    bd = res["bundle_data"]
    # EG-903: Both MR tasks preserved
    assert set(bd["engine_results"]["mr"]["task_ids"]) == {"mr_ivw", "mr_egger"}
    assert (tmp_path / "out" / "engines" / "mr" / "results.json").is_file()
    # EG-904: Config-only dataset has file_content_digest=None and content_verified=False
    l1 = bd["ledgers"]["data"][0]
    assert l1["file_content_digest"] is None
    assert l1["content_verified"] is False
    assert l1["digest_scope"] == DigestScope.CONFIGURATION.value


def test_eg_906_and_911_empirical_request_and_method_identity() -> None:
    """MT-N23: Empirical backend method_id mismatch is rejected."""
    req = EngineExecutionRequest(
        study_id="S1",
        task_id="t1",
        engine_id="mr",
        method_id="mr.ivw.fixed",
        method_version="1.0.0",
        execution_mode="empirical_execution",
        input_artifact_ids=("gwas_1",),
        input_content_digests=(None,),
        parameter_digest="abc",
    )

    def wrong_method_runner(request: EngineExecutionRequest, rng):
        return ScientificResultV3(
            result_id="r1",
            study_id=request.study_id,
            hypothesis_id="H1",
            engine="enter-mr",
            method_id="mr.egger",  # mismatch!
            method_version="1.0.0",
            estimand="causal",
            value={"beta": 0.1},
            uncertainty=None,
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.POINT_IDENTIFIED_UNDER_ASSUMPTIONS,
            validation_state=ValidationState.COMPUTED_UNVALIDATED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        )

    with pytest.raises(MethodIdentityMismatchError):
        dispatch_engine_task(
            mode="empirical_execution",
            engine="mr",
            task_id="t1",
            study_id="S1",
            rng=None,
            empirical_runners={"t1": wrong_method_runner},
            execution_request=req,
        )


def test_eg_801_802_803_806_821_824_contracts() -> None:
    # EG-801 Competing explanations: order invariant, no silent winner
    e1 = CompetingExplanation("SHARED_SIGNAL", "loc1", "H1", unresolved_conditions=("LD_MATCH",))
    e2 = CompetingExplanation("DISTINCT_SIGNALS", "loc1", "H2")
    adj_a = adjudicate_competing_explanations("loc1", [e1, e2])
    adj_b = adjudicate_competing_explanations("loc1", [e2, e1])
    assert adj_a["decision"] == ConsensusDecision.COMPETING_EXPLANATIONS.value
    assert adj_a["remaining_explanations"] == adj_b["remaining_explanations"]
    assert adj_a["unique_winner"] is None

    # EG-802 MR open conditions
    mr_check = MROpenConditionsChecklist(
        method_id="mr.ivw.fixed",
        instrument_strength=ConditionStatus.PASSED_DIAGNOSTIC,
        exclusion_restriction=ConditionStatus.OPEN,
    )
    assert mr_check.causal_identification_established is False
    assert mr_check.claim_ceiling == "MODEL_CONDITIONAL"

    # EG-803 Annotation supply vs selection
    cert = AnnotationSupplyCertificate(
        annotation_id="ann_1",
        annotation_version="v1",
        origin=AnnotationOrigin.SELECTED_ON_DISCOVERY,
        selection_dataset_ids=("gwas_1",),
        evaluation_dataset_ids=("gwas_1",),
    )
    assert cert.selection_independence == "SELECTION_DEPENDENT"
    assert cert.claim_ceiling == "EXPLORATORY_SELECTION_CONDITIONAL"

    # EG-806 Simultaneous uncertainty rejects unsupported SUPPORT
    with pytest.raises(ValueError, match="EG-806"):
        SimultaneousUncertaintyRecord(
            decision=FinalDecision.SUPPORT,
            uncertainty_type="SIMULTANEOUS",
            family_id="fam1",
            family_size=100,
            correction_method="registered",
            coverage_verified=False,
        )
    abstain_rec = SimultaneousUncertaintyRecord(
        decision=FinalDecision.ABSTAIN,
        uncertainty_type="SIMULTANEOUS",
        family_id="fam1",
        family_size=100,
        correction_method="registered",
        coverage_verified=False,
        abstention_reasons=(FibreAbstentionReason.LD_REFERENCE_MISMATCH, FibreAbstentionReason.DEPENDENCE_UNKNOWN),
        reporting_label=ReportingStatusLabel.ONE_SIDED_BOUND,
    )
    assert abstain_rec.uncertainty_status == "NOT_ESTABLISHED"
    assert ExtendedObservationState.EMPTY_WINDOW.value == "EMPTY_WINDOW"

    # EG-821 Formal verification quarantine + ALG-R4-04 dependency tiers
    rec = FormalArtifactRecord(
        artifact_id="lean_01",
        theorem_id="Thm_1",
        source_digest="deadbeef",
        status=FormalVerificationStatus.SOURCE_PRESENT,
    )
    assert rec.proof_verified is False
    tiers = compute_effective_verification_tiers(
        {"thm_a": FormalVerificationStatus.KERNEL_REPLAYED, "thm_b": FormalVerificationStatus.SOURCE_PRESENT},
        {"thm_a": ["thm_b"], "thm_b": []},
    )
    assert tiers["thm_a"] == FormalVerificationStatus.SOURCE_PRESENT

    # EG-824 Research-note promotion guard
    assert_production_method_allowed("ldsc.h2.snp")
    with pytest.raises(ResearchPromotionBlockedError):
        assert_production_method_allowed("cosine-ldsc")
