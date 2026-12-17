"""Exact observation fibres vs non-transitive approximate similarity (FMAP-B001, FMAP-B002)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

from enter_fmap.contracts.identification import (
    EquivalenceKind,
    EquivalenceWitness,
    IdentificationAssessment,
    IdentificationStatus,
)
from enter_fmap.exceptions import InvalidInputError


def partition_exact_equivalence(
    observation_map: Mapping[str, Any],
    *,
    representation_scope: str = "abstract_observation_law",
) -> tuple[EquivalenceWitness, ...]:
    """Partition parameter IDs into exact observation fibres [theta] = {theta' : P(theta') == P(theta)}."""
    if not observation_map:
        raise InvalidInputError("observation_map must be non-empty.")
    buckets: dict[Any, list[str]] = {}
    for param_id, obs_key in observation_map.items():
        buckets.setdefault(obs_key, []).append(str(param_id))
    witnesses: list[EquivalenceWitness] = []
    for idx, members in enumerate(buckets.values(), start=1):
        ordered = tuple(sorted(members))
        witnesses.append(
            EquivalenceWitness(
                witness_id=f"fibre-{idx:03d}",
                kind=EquivalenceKind.EXACT_OBSERVATIONAL,
                original_members=ordered,
                representation_scope=representation_scope,
                transitivity_assumed=True,
                assumptions=("Exact equality of declared observation law P_theta.",),
                unresolved_attribution=len(ordered) > 1,
            )
        )
    return tuple(witnesses)


def assess_approximate_similarity(
    pairs: Sequence[tuple[str, str]],
    *,
    representation_scope: str = "abstract_metric_neighborhood",
) -> tuple[EquivalenceWitness, ...]:
    """Record pairwise approximate similarity without silently collapsing into transitive equivalence classes."""
    witnesses: list[EquivalenceWitness] = []
    for idx, (a, b) in enumerate(pairs, start=1):
        witnesses.append(
            EquivalenceWitness(
                witness_id=f"approx-pair-{idx:03d}",
                kind=EquivalenceKind.APPROXIMATE_SIMILARITY,
                original_members=tuple(sorted((str(a), str(b)))),
                representation_scope=representation_scope,
                transitivity_assumed=False,
                assumptions=("Pairwise similarity within threshold; transitivity is NOT assumed.",),
                unresolved_attribution=True,
            )
        )
    return tuple(witnesses)


def assess_target_identification(
    observation_map: Mapping[str, Any],
    target_fn: Callable[[str], str],
    *,
    observed_param: str,
    model_assumptions: tuple[str, ...] = ("Declared abstract observation model",),
) -> IdentificationAssessment:
    """Determine whether target g(theta) is point-identified or partially identified on fibre [theta]."""
    if observed_param not in observation_map:
        raise InvalidInputError(f"observed_param {observed_param!r} not in observation_map.")
    fibres = partition_exact_equivalence(observation_map)
    obs_val = observation_map[observed_param]
    fibre_members = tuple(sorted(k for k, v in observation_map.items() if v == obs_val))
    target_values = tuple(sorted({str(target_fn(m)) for m in fibre_members}))
    relevant_witnesses = tuple(w for w in fibres if observed_param in w.original_members)

    if len(target_values) == 1:
        return IdentificationAssessment(
            status=IdentificationStatus.POINT_IDENTIFIED,
            point_identified=True,
            identified_set=target_values,
            equivalence_witnesses=relevant_witnesses,
            model_assumptions=model_assumptions,
            limitations=("Point identification is conditional on the declared observation model (FMAP-INV-023).",),
        )
    return IdentificationAssessment(
        status=IdentificationStatus.PARTIALLY_IDENTIFIED,
        point_identified=False,
        identified_set=target_values,
        equivalence_witnesses=relevant_witnesses,
        model_assumptions=model_assumptions,
        limitations=(
            "Multiple distinct target values share an identical observation law; point promotion prohibited (FMAP-INV-009).",
        ),
    )
