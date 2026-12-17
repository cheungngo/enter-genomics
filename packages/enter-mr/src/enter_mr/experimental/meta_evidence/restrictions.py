"""Fail-closed restrictions preventing meta-regression results from silently acting as MR instruments (RES-INV-014)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class MetaEvidenceRestrictionDecision:
    admissible_as_iv_instrument: bool
    reason: str
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "admissible_as_iv_instrument": self.admissible_as_iv_instrument,
            "reason": self.reason,
            "bar_increment": self.bar_increment,
        }


def validate_meta_evidence_for_mr(evidence: dict[str, Any]) -> MetaEvidenceRestrictionDecision:
    """Reject meta-regression outputs submitted as validated Mendelian-randomization instruments."""
    source_kind = str(evidence.get("source_kind", "")).lower()
    if source_kind in {"meta_regression", "margin_mega", "mr_mega", "study_level_heterogeneity"}:
        raise ValueError(
            "Meta-regression or cohort-heterogeneity output cannot be used as a validated MR instrument (RES-INV-014)."
        )
    if not evidence.get("independent_iv_assumptions_declared", False):
        return MetaEvidenceRestrictionDecision(
            admissible_as_iv_instrument=False,
            reason="Independent instrumental-variable assumptions are not declared.",
        )
    return MetaEvidenceRestrictionDecision(
        admissible_as_iv_instrument=False,
        reason="External evidence requires independent instrument validation prior to MR estimation.",
    )
