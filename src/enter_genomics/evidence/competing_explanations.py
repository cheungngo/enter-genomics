"""Competing-explanation consensus engine (EG-801 / ENTER-EXPLAIN / EG-ALG-09 / EG-ALG-09B)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.algorithms.consensus_and_capacity import compute_robustness_radius
from enter_genomics.version import BAR_INCREMENT


class ConsensusDecision(str, Enum):
    CONSISTENT_WITHIN_SCOPE = "CONSISTENT_WITHIN_SCOPE"
    COMPETING_EXPLANATIONS = "COMPETING_EXPLANATIONS"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"
    NONCOMPARABLE_ESTIMANDS = "NONCOMPARABLE_ESTIMANDS"
    CONTRADICTORY_EVIDENCE = "CONTRADICTORY_EVIDENCE"
    RESOLVED_WITHIN_MODEL = "RESOLVED_WITHIN_MODEL"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True)
class CompetingExplanation:
    explanation_id: str
    entity_id: str
    hypothesis_id: str
    compatible_evidence_ids: tuple[str, ...] = ()
    conflicting_evidence_ids: tuple[str, ...] = ()
    exclusion_witness_sources: tuple[tuple[str, ...], ...] = ()
    required_assumptions: tuple[str, ...] = ()
    unresolved_conditions: tuple[str, ...] = ()
    discriminating_evidence: tuple[str, ...] = ()
    status: str = "COMPATIBLE"

    def to_dict(self) -> dict[str, Any]:
        return {
            "explanation_id": self.explanation_id,
            "entity_id": self.entity_id,
            "hypothesis_id": self.hypothesis_id,
            "compatible_evidence_ids": list(self.compatible_evidence_ids),
            "conflicting_evidence_ids": list(self.conflicting_evidence_ids),
            "exclusion_witness_sources": [list(s) for s in self.exclusion_witness_sources],
            "required_assumptions": list(self.required_assumptions),
            "unresolved_conditions": list(self.unresolved_conditions),
            "discriminating_evidence": list(self.discriminating_evidence),
            "status": self.status,
        }


def adjudicate_competing_explanations(
    entity_id: str,
    explanations: Sequence[CompetingExplanation],
    *,
    estimands_comparable: bool = True,
    disruption_budget: float = 0.0,
    source_costs: Mapping[str, float] | None = None,
    independent_replication: str = "NOT_ESTABLISHED",
) -> dict[str, Any]:
    """Retain every explanation lacking a valid exclusion witness above disruption_budget (EG-801).

    Invariants:
    - Order of explanations or evidence does not alter the retained set.
    - Missing evidence cannot eliminate an explanation.
    - Correlated methods sharing one source cannot manufacture robustness beyond that source's cost.
    - A single retained explanation is marked RESOLVED_WITHIN_MODEL (never biological truth).
    """
    if not estimands_comparable:
        return {
            "entity_id": entity_id,
            "decision": ConsensusDecision.NONCOMPARABLE_ESTIMANDS.value,
            "remaining_explanations": sorted(e.explanation_id for e in explanations),
            "excluded_explanations": [],
            "identification_state": "UNIDENTIFIED",
            "unique_winner": None,
            "independent_replication": independent_replication,
            "bar_increment": BAR_INCREMENT,
        }

    if not explanations:
        return {
            "entity_id": entity_id,
            "decision": ConsensusDecision.INSUFFICIENT_INFORMATION.value,
            "remaining_explanations": [],
            "excluded_explanations": [],
            "identification_state": "UNIDENTIFIED",
            "unique_winner": None,
            "independent_replication": independent_replication,
            "bar_increment": BAR_INCREMENT,
        }

    retained: list[str] = []
    excluded: list[str] = []
    radii: dict[str, float] = {}
    discriminating: list[str] = []

    for exp in sorted(explanations, key=lambda x: x.explanation_id):
        rad = compute_robustness_radius(
            exp.explanation_id,
            exp.exclusion_witness_sources,
            source_costs=source_costs,
        )
        radii[exp.explanation_id] = rad.robustness_radius
        if rad.robustness_radius <= disruption_budget + 1e-12:
            retained.append(exp.explanation_id)
            for req in exp.discriminating_evidence:
                if req not in discriminating:
                    discriminating.append(req)
        else:
            excluded.append(exp.explanation_id)

    if len(retained) == 0:
        decision = ConsensusDecision.CONTRADICTORY_EVIDENCE
        ident_state = "UNIDENTIFIED"
        winner = None
    elif len(retained) == 1:
        # Check if unresolved conditions remain on the sole surviving explanation
        sole = next(e for e in explanations if e.explanation_id == retained[0])
        if sole.unresolved_conditions:
            decision = ConsensusDecision.CONSISTENT_WITHIN_SCOPE
            ident_state = "PARTIALLY_IDENTIFIED"
            winner = None
        else:
            decision = ConsensusDecision.RESOLVED_WITHIN_MODEL
            ident_state = "POINT_IDENTIFIED_UNDER_ASSUMPTIONS"
            winner = retained[0]
    else:
        decision = ConsensusDecision.COMPETING_EXPLANATIONS
        ident_state = "SET_IDENTIFIED"
        winner = None

    return {
        "entity_id": entity_id,
        "decision": decision.value,
        "remaining_explanations": retained,
        "excluded_explanations": excluded,
        "robustness_radii": radii,
        "disruption_budget": float(disruption_budget),
        "identification_state": ident_state,
        "unique_winner": winner,
        "discriminating_evidence_needed": discriminating,
        "independent_replication": independent_replication,
        "bar_increment": BAR_INCREMENT,
    }
