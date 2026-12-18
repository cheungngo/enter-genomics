"""ATLAS-R2 multi-trait contrast assessment preserving shared-cue ambiguity (Psy01-A)."""
from __future__ import annotations
from dataclasses import dataclass
from enter_magma.cellular.experimental.nonvac_scdrs.contracts import TraitContrastStatus


@dataclass(frozen=True, slots=True)
class TraitContrastAssessment:
    trait_a: str
    trait_b: str
    shared_feature_fraction: float
    status: TraitContrastStatus
    clinical_risk_prediction_permitted: bool = False
    bar_increment: int = 0


def assess_trait_contrast(
    trait_a: str,
    trait_b: str,
    score_a: float,
    score_b: float,
    *,
    shared_feature_fraction: float,
    ambiguity_margin: float = 0.5,
) -> TraitContrastAssessment:
    if not (0.0 <= shared_feature_fraction <= 1.0):
        raise ValueError("shared_feature_fraction must lie in [0, 1].")
    diff = abs(score_a - score_b)
    if shared_feature_fraction >= 0.5 or diff < ambiguity_margin:
        status = TraitContrastStatus.SHARED_TRAIT_EVIDENCE
    elif score_a > score_b:
        status = TraitContrastStatus.TRAIT_A_RELATIVE_ASSOCIATION
    else:
        status = TraitContrastStatus.TRAIT_B_RELATIVE_ASSOCIATION
    return TraitContrastAssessment(
        trait_a=trait_a,
        trait_b=trait_b,
        shared_feature_fraction=shared_feature_fraction,
        status=status,
        clinical_risk_prediction_permitted=False,
        bar_increment=0,
    )
