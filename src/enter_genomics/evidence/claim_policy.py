"""Exhaustive claim-ceiling policy & compositional claim-meet algebra (EG-905, EG-ALG-16, EG-ALG-16B)."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from enter_genomics.algorithms.consensus_and_capacity import claim_ceiling_meet
from enter_genomics.version import BAR_INCREMENT

# Exhaustive mapping from IdentificationState values to maximum claim ceiling (EG-905).
# Unknown or unrecognized states NEVER fall back to MODEL_CONDITIONAL.
EXHAUSTIVE_IDENTIFICATION_CEILINGS: Mapping[str, str] = {
    "UNIDENTIFIED": "NO_SCIENTIFIC_CLAIM_UNIDENTIFIED",
    "NON_CAUSAL_ESTIMAND": "ASSOCIATION_ONLY",
    "ASSOCIATION_ONLY": "ASSOCIATION_ONLY",
    "NOT_APPLICABLE": "ASSOCIATION_ONLY",
    "SET_IDENTIFIED": "PARTIAL_IDENTIFICATION_ONLY",
    "PARTIALLY_IDENTIFIED": "PARTIAL_IDENTIFICATION_ONLY",
    "WEAKLY_IDENTIFIED": "PARTIAL_IDENTIFICATION_ONLY",
    "POINT_IDENTIFIED_UNDER_ASSUMPTIONS": "MODEL_CONDITIONAL",
    "MODEL_CONDITIONAL": "MODEL_CONDITIONAL",
}


def evaluate_result_claim_ceiling(payload: Mapping[str, Any]) -> str:
    """Exhaustively map observation, experimental flag, and identification state to claim ceiling (EG-905 / EG-912)."""
    obs = str(payload.get("observation_state", "NOT_EVALUATED"))
    if obs != "OBSERVED":
        return "NO_SCIENTIFIC_CLAIM_UNOBSERVED"

    if bool(payload.get("experimental", False)):
        return "EXPERIMENTAL_INTERPRETATION_ONLY"

    val_state = str(payload.get("validation_state", "NOT_VALIDATED"))
    if val_state == "INVALID":
        return "NO_SCIENTIFIC_CLAIM_INVALID"

    ident = str(payload.get("identification_state", "UNIDENTIFIED"))
    if ident not in EXHAUSTIVE_IDENTIFICATION_CEILINGS:
        return "REFUSE_UNKNOWN_IDENTIFICATION_STATE"
    return EXHAUSTIVE_IDENTIFICATION_CEILINGS[ident]


def evaluate_compositional_claim_guard(
    policy_permissions: Mapping[str, Sequence[str]],
    universe: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Compute compositional claim-ceiling intersection C* = cap_i C_i and minimal denial certificates."""
    res = claim_ceiling_meet(policy_permissions, universe=universe)
    return {
        "admissible_claims": res["admissible_claims"],
        "denial_certificates": res["denial_certificates"],
        "policy_count": res["policy_count"],
        "bar_increment": BAR_INCREMENT,
    }
