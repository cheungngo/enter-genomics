"""Tests for FMAP-R5 Resolution-Cert contracts, refinement, and adapters."""

from __future__ import annotations

import pytest

from enter_fmap.adapters.coloc_configuration import adapt_coloc_configuration
from enter_fmap.adapters.meta_design import adapt_meta_design
from enter_fmap.adapters.twas_resolution import adapt_twas_resolution
from enter_fmap.contracts.identification import IdentificationStatus
from enter_fmap.resolution import (
    ResolutionClass,
    ResolutionComparison,
    compare_identified_sets,
    verify_original_membership_preserved,
)


def test_refinement_classes_and_witness_guards() -> None:
    eq = compare_identified_sets(
        target_id="g_isoform",
        coarse_observation_id="gene_sum",
        fine_observation_id="isoform_duplicate",
        coarse_identified_set=["(1,3)", "(2,2)", "(3,1)"],
        fine_identified_set=["(1,3)", "(2,2)", "(3,1)"],
    )
    assert eq.resolution_class is ResolutionClass.EQUIVALENT_RESOLUTION

    strict = compare_identified_sets(
        target_id="g_isoform",
        coarse_observation_id="gene_sum",
        fine_observation_id="isoform_resolved",
        coarse_identified_set=["(1,3)", "(2,2)", "(3,1)"],
        fine_identified_set=["(2,2)"],
        witness_ids=["WIT-1"],
    )
    assert strict.resolution_class is ResolutionClass.STRICT_REFINEMENT

    assump = compare_identified_sets(
        target_id="g_isoform",
        coarse_observation_id="gene_sum",
        fine_observation_id="isoform_model",
        coarse_identified_set=["(1,3)", "(2,2)"],
        fine_identified_set=["(2,2)"],
        additional_assumptions=["equal_isoform_weights"],
    )
    assert assump.resolution_class is ResolutionClass.ASSUMPTION_DRIVEN_REFINEMENT

    incomp = compare_identified_sets(
        target_id="g",
        coarse_observation_id="c",
        fine_observation_id="f",
        coarse_identified_set=["a"],
        fine_identified_set=["b"],
        common_parameter_space=False,
    )
    assert incomp.resolution_class is ResolutionClass.INCOMPARABLE_MODELS

    with pytest.raises(ValueError):
        ResolutionComparison(
            target_id="g",
            coarse_observation_id="c",
            fine_observation_id="f",
            resolution_class=ResolutionClass.STRICT_REFINEMENT,
            coarse_identified_set=("a", "b"),
            fine_identified_set=("a",),
            witness_ids=(),
        )


def test_membership_preservation_and_adapters() -> None:
    res = verify_original_membership_preserved(["iso1", "iso2"], ["iso1"])
    assert res["preserved"] is False
    assert res["missing_members"] == ["iso2"]

    tw = adapt_twas_resolution({
        "target_id": "t",
        "coarse_observation_id": "gene",
        "fine_observation_id": "iso",
        "coarse_identified_set": ["x1", "x2"],
        "fine_identified_set": ["x1", "x2"],
    })
    assert tw.resolution_class is ResolutionClass.EQUIVALENT_RESOLUTION

    col = adapt_coloc_configuration({"compatible_explanations": ["SERIAL", "CONCURRENT"]})
    assert col.status is IdentificationStatus.PARTIALLY_IDENTIFIED
    assert col.point_identified is False

    md = adapt_meta_design({"estimable": False})
    assert md.status is IdentificationStatus.NON_IDENTIFIED
    assert md.point_identified is False
