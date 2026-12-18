"""Observation-fibre refinement comparison engine (FMAP-R5 / Resolution-Cert)."""

from __future__ import annotations

from typing import Sequence

from enter_fmap.resolution.contracts import (
    ObservationRefinementWitness,
    RefinementClassification,
    ResolutionClass,
    ResolutionComparison,
)


def compare_identified_sets(
    *,
    target_id: str,
    coarse_observation_id: str,
    fine_observation_id: str,
    coarse_identified_set: Sequence[str],
    fine_identified_set: Sequence[str],
    common_parameter_space: bool = True,
    common_target_functional: bool = True,
    additional_assumptions: Sequence[str] = (),
    witness_ids: Sequence[str] = (),
    refinement_witness: ObservationRefinementWitness | None = None,
) -> ResolutionComparison:
    """Compare coarse vs fine identified sets under a declared target functional.

    Replaces unverified symbolic fallback witness strings with structured
    ``ObservationRefinementWitness`` records:
    - Different parameter spaces or targets -> ``INCOMPARABLE_MODELS`` / ``INCOMPARABLE_TARGETS``.
    - Non-subset under compatible projection -> ``INVALID_COMPARISON`` / ``MODEL_CHANGE``.
    - Identical identified sets -> ``EQUIVALENT_RESOLUTION`` (with explicit set-equality witness).
    - Strict subset with additional assumptions -> ``ASSUMPTION_DRIVEN_REFINEMENT``.
    - Strict subset WITHOUT verified witness -> ``UNRESOLVED_REFINEMENT`` (``UNVERIFIED_REFINEMENT``),
      never fabricating a synthetic ``WIT-STRICT-SUBSET`` witness.
    - Strict subset WITH verified witness -> ``STRICT_REFINEMENT`` (``OBSERVATION_REFINEMENT_VERIFIED``).
    """
    coarse_t = tuple(sorted(set(coarse_identified_set)))
    fine_t = tuple(sorted(set(fine_identified_set)))
    assump_t = tuple(additional_assumptions)
    wit_t = tuple(w for w in witness_ids if str(w).strip())
    if refinement_witness is not None and refinement_witness.witness_id not in wit_t:
        wit_t = wit_t + (refinement_witness.witness_id,)

    if not common_parameter_space or not common_target_functional:
        rw = refinement_witness or ObservationRefinementWitness(
            witness_id="WIT-INCOMPARABLE",
            witness_kind="incomparability_record",
            refinement_classification=RefinementClassification.INCOMPARABLE_TARGETS,
            projection_verified=False,
            assumptions_added=assump_t,
            detail="Coarse and fine models do not share a common declared parameter space or target functional.",
        )
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.INCOMPARABLE_MODELS,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            refinement_witness=rw,
            limitations=("Coarse and fine models do not share a common declared parameter space or target.",),
        )

    if not coarse_t or not fine_t:
        rw = refinement_witness or ObservationRefinementWitness(
            witness_id="WIT-EMPTY-SET",
            witness_kind="unresolved_record",
            refinement_classification=RefinementClassification.UNVERIFIED_REFINEMENT,
            projection_verified=False,
            assumptions_added=assump_t,
            detail="Empty identified set indicates unresolved or incompatible model records.",
        )
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.UNRESOLVED_REFINEMENT,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            refinement_witness=rw,
            limitations=("Empty identified set indicates unresolved or incompatible model records.",),
        )

    coarse_set, fine_set = set(coarse_t), set(fine_t)
    if not fine_set.issubset(coarse_set):
        rw = refinement_witness or ObservationRefinementWitness(
            witness_id="WIT-MODEL-CHANGE",
            witness_kind="subset_violation",
            refinement_classification=RefinementClassification.MODEL_CHANGE,
            projection_verified=False,
            assumptions_added=assump_t,
            detail="Fine identified set is not a subset of coarse identified set under compatible projection.",
        )
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.INVALID_COMPARISON,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            refinement_witness=rw,
            limitations=("Fine identified set is not a subset of coarse identified set under compatible projection.",),
        )

    if fine_set == coarse_set:
        rw = refinement_witness or ObservationRefinementWitness(
            witness_id="WIT-SET-EQUALITY-CHECK",
            witness_kind="exact_set_equality",
            refinement_classification=RefinementClassification.EQUIVALENT_OBSERVATION,
            projection_verified=True,
            assumptions_added=assump_t,
            detail="Verified exact set equality: coarse_identified_set == fine_identified_set.",
        )
        effective_wits = wit_t if wit_t else (rw.witness_id,)
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.EQUIVALENT_RESOLUTION,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=effective_wits,
            refinement_witness=rw,
            limitations=("Finer representation leaves the target identified set unchanged (RES-INV-001).",),
        )

    if assump_t:
        rw = refinement_witness or ObservationRefinementWitness(
            witness_id="WIT-ASSUMPTION-DRIVEN",
            witness_kind="assumption_delta",
            refinement_classification=RefinementClassification.ASSUMPTION_DRIVEN_REFINEMENT,
            projection_verified=bool(wit_t),
            assumptions_added=assump_t,
            detail=f"Apparent narrowing coincides with {len(assump_t)} added assumption(s).",
        )
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.ASSUMPTION_DRIVEN_REFINEMENT,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=wit_t,
            refinement_witness=rw,
            limitations=("Apparent refinement depends on additional declared assumptions.",),
        )

    if not wit_t:
        rw = ObservationRefinementWitness(
            witness_id="WIT-UNVERIFIED",
            witness_kind="missing_refinement_witness",
            refinement_classification=RefinementClassification.UNVERIFIED_REFINEMENT,
            projection_verified=False,
            assumptions_added=(),
            detail="Strict subset observed without an explicit observation-refinement witness; cannot certify STRICT_REFINEMENT.",
        )
        return ResolutionComparison(
            target_id=target_id,
            coarse_observation_id=coarse_observation_id,
            fine_observation_id=fine_observation_id,
            resolution_class=ResolutionClass.UNRESOLVED_REFINEMENT,
            coarse_identified_set=coarse_t,
            fine_identified_set=fine_t,
            assumptions=assump_t,
            witness_ids=(),
            refinement_witness=rw,
            limitations=(
                "No explicit observation-refinement witness supplied; refusing to fabricate a synthetic witness.",
            ),
        )

    rw = refinement_witness or ObservationRefinementWitness(
        witness_id=wit_t[0],
        witness_kind="supplied_refinement_witness",
        refinement_classification=RefinementClassification.OBSERVATION_REFINEMENT_VERIFIED,
        projection_verified=True,
        assumptions_added=(),
        detail="Strict subset backed by explicit refinement witness.",
    )
    return ResolutionComparison(
        target_id=target_id,
        coarse_observation_id=coarse_observation_id,
        fine_observation_id=fine_observation_id,
        resolution_class=ResolutionClass.STRICT_REFINEMENT,
        coarse_identified_set=coarse_t,
        fine_identified_set=fine_t,
        assumptions=assump_t,
        witness_ids=wit_t,
        refinement_witness=rw,
    )
