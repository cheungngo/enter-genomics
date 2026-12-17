"""Platform-wide metamorphic & governance invariant tests (EG-MT-007..EG-MT-030)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from enter_genomics.companion import build_companion_model
from enter_genomics.evidence import (
    ContradictionCategory,
    ContradictionLog,
    EvidenceAxes,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
)
from enter_genomics.experimental import ExperimentalQuarantineError, run_experimental_probe
from enter_genomics.governance import GovernancePromotionError, PromotionPolicy
from enter_genomics.workflow import compile_plan, named_rng, replay_bundle, run_study_plan, validate_manifest, verify_bundle


def test_eg_mt_007_008_021_independence_and_donor_deduplication() -> None:
    g = EvidenceGraph()
    # Two filenames pointing to identical primary GWAS content_digest
    g.add_node("ds:gwas_copy_1", EvidenceNodeType.DATASET, "gwas_a.tsv", content_digest="abc123")
    g.add_node("ds:gwas_copy_2", EvidenceNodeType.DATASET, "gwas_b.tsv", content_digest="abc123")
    # Five distinct analytical methods reading that same GWAS
    for m in ("ldsc", "magma", "twas", "coloc", "mr"):
        g.add_node(f"method:{m}", EvidenceNodeType.METHOD, m)
    summary = g.count_independent_primary_datasets()
    assert summary["independent_primary_datasets"] == 1
    assert summary["total_analysis_methods"] == 5

    # EG-MT-021: Duplicate donor libraries do not increment independent donor count
    g.add_node("lib1", EvidenceNodeType.BIOLOGICAL_MEASUREMENT, "lib1", metadata={"donor_id": "DONOR_01"})
    g.add_node("lib2", EvidenceNodeType.BIOLOGICAL_MEASUREMENT, "lib2", metadata={"donor_id": "DONOR_01"})
    g.add_node("lib3", EvidenceNodeType.BIOLOGICAL_MEASUREMENT, "lib3", metadata={"donor_id": "DONOR_02"})
    assert g.count_independent_donors() == 2


def test_eg_mt_010_named_rng_stream_determinism() -> None:
    r1 = named_rng(study_id="S1", engine_id="mr", method_id="ivw", master_seed=2026)
    r2 = named_rng(study_id="S1", engine_id="mr", method_id="ivw", master_seed=2026)
    assert np.array_equal(r1.normal(size=10), r2.normal(size=10))


def test_eg_mt_024_experimental_quarantine_blocks_confirmatory_promotion() -> None:
    with pytest.raises(ExperimentalQuarantineError):
        run_experimental_probe("cat0_curvature", {"kappa": 0.1}, allow_experimental=False)
    exp_res = run_experimental_probe("cat0_curvature", {"kappa": 0.1}, allow_experimental=True)
    assert exp_res.experimental is True
    policy = PromotionPolicy(allow_experimental=False)
    with pytest.raises(GovernancePromotionError):
        policy.assert_confirmatory_eligible(exp_res)


def test_eg_mt_026_missing_empirical_path_refused_no_synthetic_fallback() -> None:
    bad_manifest = {
        "schema_version": "1.0",
        "study": {"id": "EMP-1", "mode": "empirical"},
        "data": {
            "genome_build": "GRCh38",
            "datasets": {"outcome": {"path": "/nonexistent/path/outcome.tsv.gz"}},
        },
        "analysis": {"mr": {"enabled": True}},
    }
    val = validate_manifest(bad_manifest)
    assert val["valid"] is False
    assert any("silent synthetic fallback is prohibited" in e for e in val["errors"])


def test_eg_mt_029_contradiction_log_preserves_prior_tensions() -> None:
    log = ContradictionLog()
    log.record(ContradictionCategory.TWAS_COLOC_DISAGREEMENT, "GENE1", ("enter-twas", "enter-coloc"), "TWAS sig without coloc")
    log.record(ContradictionCategory.SAMPLE_DEPENDENCE, "GENE1", ("enter-twas", "enter-mr"), "Shared outcome GWAS")
    assert len(log.records) == 2
    assert log.records[0].category == ContradictionCategory.TWAS_COLOC_DISAGREEMENT


def test_eg_mt_009_013_028_030_bundle_checksums_modes_and_replay(tmp_path: Path) -> None:
    manifest = {
        "schema_version": "1.0",
        "study": {"id": "EG-MT-STUDY", "title": "Metamorphic test study", "mode": "synthetic_validation", "seed": 2026},
        "data": {
            "genome_build": "GRCh38",
            "datasets": {"exposure": {"source": "synthetic", "dataset_id": "EXP1"}},
        },
        "analysis": {
            "ldsc": {"enabled": True},
            "coloc": {"enabled": True},
            "mr": {"enabled": True},
        },
    }
    plan = compile_plan(manifest)
    out_dir = tmp_path / "run1"
    run_res = run_study_plan(plan, out_dir)
    assert verify_bundle(out_dir)["ok"] is True

    # EG-MT-009: Report mode does not alter numerical results
    m_grounded = build_companion_model(run_res["bundle_data"], mode="grounded")
    m_develop = build_companion_model(run_res["bundle_data"], mode="develop")
    m_plain = build_companion_model(run_res["bundle_data"], mode="plain")
    assert m_grounded["numerical_results"] == m_develop["numerical_results"] == m_plain["numerical_results"]

    # EG-MT-030: Numerical replay matches exactly (R5)
    replay_res = replay_bundle(out_dir, tmp_path / "replay1")
    assert replay_res["ok"] is True
    assert replay_res["reproducibility_level"] == "R5"

    # EG-MT-013: Removing a checksum entry fails verification
    cs = out_dir / "checksums.sha256"
    lines = cs.read_text(encoding="utf-8").splitlines()
    cs.write_text("\n".join(lines[1:]) + "\n", encoding="utf-8")
    assert verify_bundle(out_dir)["ok"] is False


def test_clinical_axis_promotion_forbidden() -> None:
    with pytest.raises(ValueError):
        EvidenceAxes(entity_id="GENE1", a12_clinical_evidence="CLINICALLY_PROVEN")
