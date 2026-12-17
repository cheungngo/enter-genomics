"""Abstract identification fibres and numerical matrix diagnostics tests."""

from __future__ import annotations

import numpy as np

from enter_fmap import (
    EquivalenceKind,
    IdentificationStatus,
    MatrixPropertyStatus,
    assess_approximate_similarity,
    assess_matrix_representation,
    assess_target_identification,
    partition_exact_equivalence,
)


def test_exact_observation_fibre_partial_vs_point_identification() -> None:
    # theta_1 and theta_2 share identical observation law "obs_X"
    obs_map = {"theta_1": "obs_X", "theta_2": "obs_X", "theta_3": "obs_Y"}
    fibres = partition_exact_equivalence(obs_map)
    assert len(fibres) == 2

    # Non-constant target on fibre -> PARTIALLY_IDENTIFIED
    partial = assess_target_identification(obs_map, lambda t: f"target_{t}", observed_param="theta_1")
    assert partial.status is IdentificationStatus.PARTIALLY_IDENTIFIED
    assert partial.point_identified is False
    assert set(partial.identified_set) == {"target_theta_1", "target_theta_2"}

    # Constant target on fibre -> POINT_IDENTIFIED
    point = assess_target_identification(
        obs_map,
        lambda t: "shared_group" if t in ("theta_1", "theta_2") else "other",
        observed_param="theta_1",
    )
    assert point.status is IdentificationStatus.POINT_IDENTIFIED
    assert point.point_identified is True
    assert point.identified_set == ("shared_group",)


def test_approximate_similarity_does_not_assume_transitivity() -> None:
    witnesses = assess_approximate_similarity([("A", "B"), ("B", "C")])
    assert len(witnesses) == 2
    for w in witnesses:
        assert w.kind is EquivalenceKind.APPROXIMATE_SIMILARITY
        assert w.transitivity_assumed is False


def test_rank_deficient_psd_distinguished_from_corrupted_matrix() -> None:
    rank1_psd = np.array([[1.0, 1.0], [1.0, 1.0]])
    res_psd = assess_matrix_representation(rank1_psd, artifact_id="gram-rank1")
    assert res_psd.representation_status is MatrixPropertyStatus.RANK_DEFICIENT_VALID
    assert res_psd.rank == 1
    assert res_psd.scientific_compatibility_status == "unassessed"

    indef = np.array([[1.0, 2.0], [2.0, 1.0]])
    res_indef = assess_matrix_representation(indef, artifact_id="bad-indef")
    assert res_indef.representation_status is MatrixPropertyStatus.FAILED
