"""Experimental quarantine runtime guard (FMAP-INV-018, FMAP-INV-020)."""

from __future__ import annotations

from enter_fmap.contracts.governance import GovernanceDecision
from enter_fmap.exceptions import ExperimentalPromotionError


def assert_non_promotable_experimental(decision: GovernanceDecision) -> None:
    """Explicit runtime guard (active under python -O) blocking experimental promotion."""
    if decision.experimental and decision.promotable:
        raise ExperimentalPromotionError(
            "Experimental outputs cannot be marked promotable (FMAP-INV-018)."
        )
    if decision.causal_promotion or decision.clinical_promotion:
        raise ExperimentalPromotionError(
            "Automatic causal or clinical promotion is prohibited (FMAP-INV-006 / FMAP-INV-007)."
        )
