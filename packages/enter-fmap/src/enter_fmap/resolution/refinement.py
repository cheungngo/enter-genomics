"""Observation-fibre refinement comparison engine (FMAP-R5 / Resolution-Cert)."""

from __future__ import annotations

from typing import Sequence

from enter_fmap.resolution.contracts import ResolutionClass, ResolutionComparison


def compare_identified_sets(
    *,
    target_id: str,
    coarse_observation_id: str,
    fine_observation_id: str,
    coarse_identified_set: Sequence[str],
    fine_identified_set: Sequence[str],
    common_parameter_space: bool = True,
    additional_assumptions: Sequence[str] = (),
    witness_ids: Sequence[str] = (),
) -> ResolutionComparison:
    """Compare coarse vs fine identified sets under a declared target functional.

    Implements Section 10.2:
    - If models do not share a common parameter space -> INCOMPARABLE_MODELS.
    - If fine_set is not a subset of coarse_set -> INVALID_COMPARISON (violates compatible refinement).
    - If fine_set == coarse_set -> EQUIVALENT_RESOLUTION (finer dim != more information, RES-INV-001).
    - If fine_set is a strict subset of coarse_set and additional assumptions were added -> ASSUMPTION_DRIVEN_REFINEMENT.
    - If fine_set is a strict subset of coarse_set with witnesses -> STRICT_REFINEMENT.
    """
    coarse_t = tuple(sorted(set(coarse_identified_set)))
    fine_t = tuple(sorted(set(fine_identified_set)))
    assump_t = tuple(additional_assumptions)
    wit_t = tuple(witness_ids)

    if not common_parameter_space:
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.INCOMPARABLE_MODELS,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            limitations=("Coarse and fine models do not share a common declared parameter space.",),
        )

    if not coarse_t or not fine_t:
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.UNRESOLVED_REFINEMENT,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            limitations=("Empty identified set indicates unresolved or incompatible model records.",),
        )

    coarse_set, fine_set = set(coarse_t), set(fine_t)
    if not fine_set.issubset(coarse_set):
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.INVALID_COMPARISON,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            limitations=("Fine identified set is not a subset of coarse identified set under compatible projection.",),
        )

    if fine_set == coarse_set:
        w = wit_t or ("WIT-EQUIV-IDENTICAL-TARGET-SET",)
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.EQUIVALENT_RESOLUTION,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=w,
            limitations=("Finer representation leaves the target identified set unchanged (RES-INV-001).",),
        )

    if assump_t:
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.ASSUMPTION_DRIVEN_REFINEMENT,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            limitations=("Apparent refinement depends on additional declared assumptions.",),
        )

    w = wit_t or ("WIT-STRICT-SUBSET",)
    return ResolutionComparison(
        target_id=target_id,
        coarse_observation_id=coarse_observation_id,
        fine_observation_id=fine_observation_id,
        resolution_class=ResolutionClass.STRICT_REFINEMENT,
        coarse_identified_set=coarse_t,
        fine_identified_set=fine_t,
        assumptions=assump_t,
        witness_ids=w,
    )
