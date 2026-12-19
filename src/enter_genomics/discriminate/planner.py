"""Next Evidence Planner & Quarantined Research Diagnostics (ENTER-SIS 4.0 / Sections 13 & 21).

Experimental research algorithms (ENTER-MRC, ENTER-ESA, ENTER-PEC, ENTER-ILA, ENTER-RF)
are strictly quarantined (experimental=True, bar_increment=0) until validated.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from enter_genomics.version import BAR_INCREMENT


@dataclass(frozen=True)
class CandidateFollowUpAction:
    action_id: str
    question: str
    proposed_analysis: str
    required_datasets: tuple[str, ...]
    uncertainty_before: float
    expected_uncertainty_after: float
    estimated_cost: float
    adds_independent_information: bool = True

    @property
    def expected_utility(self) -> float:
        if not self.adds_independent_information or self.estimated_cost <= 0.0:
            return 0.0
        delta = max(0.0, self.uncertainty_before - self.expected_uncertainty_after)
        return float(delta / self.estimated_cost)

    def to_dict(self) -> dict[str, Any]:
        return {
            "action_id": self.action_id,
            "question": self.question,
            "proposed_analysis": self.proposed_analysis,
            "required_datasets": list(self.required_datasets),
            "uncertainty_before": self.uncertainty_before,
            "expected_uncertainty_after": self.expected_uncertainty_after,
            "estimated_cost": self.estimated_cost,
            "adds_independent_information": self.adds_independent_information,
            "expected_utility": self.expected_utility,
        }


def rank_next_evidence_actions(actions: Sequence[CandidateFollowUpAction]) -> dict[str, Any]:
    """Rank candidate follow-up analyses by U(a) = E[Uncertainty_before - Uncertainty_after] / Cost(a)."""
    ranked = sorted(actions, key=lambda a: (-a.expected_utility, a.action_id))
    return {
        "experimental": True,
        "research_program": "ENTER-DISCRIMINATE",
        "ranked_actions": [a.to_dict() for a in ranked],
        "non_informative_actions": [a.action_id for a in ranked if a.expected_utility == 0.0],
        "bar_increment": BAR_INCREMENT,
    }


def evidence_saturation_audit(
    ambiguity_before: float,
    ambiguity_after: float,
    *,
    added_evidence_id: str,
) -> dict[str, Any]:
    """ENTER-ESA (experimental): Delta_resolution(E_j) = R(E) - R(E U E_j)."""
    delta = float(ambiguity_before - ambiguity_after)
    return {
        "algorithm": "ENTER-ESA",
        "experimental": True,
        "added_evidence_id": added_evidence_id,
        "delta_resolution": delta,
        "provides_new_resolution": delta > 1e-9,
        "bar_increment": BAR_INCREMENT,
    }


def information_loss_audit(stage_counts: Mapping[str, int]) -> dict[str, Any]:
    """ENTER-ILA (experimental): Track observation retention across successive pipeline transitions."""
    items = list(stage_counts.items())
    transitions: list[dict[str, Any]] = []
    for i in range(1, len(items)):
        prev_name, prev_n = items[i - 1]
        cur_name, cur_n = items[i]
        frac = float(cur_n / prev_n) if prev_n > 0 else 0.0
        transitions.append({
            "from": prev_name,
            "to": cur_name,
            "retained_count": int(cur_n),
            "retention_fraction": frac,
        })
    return {
        "algorithm": "ENTER-ILA",
        "experimental": True,
        "stages": dict(stage_counts),
        "transitions": transitions,
        "note": "Observation retention fraction does not equal statistical information retention.",
        "bar_increment": BAR_INCREMENT,
    }
