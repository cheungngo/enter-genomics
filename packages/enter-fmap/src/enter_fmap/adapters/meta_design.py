"""Adapter translating Margin-MEGA design-estimability records into FMAP-R5 IdentificationAssessment."""

from __future__ import annotations

from typing import Any

from enter_fmap.contracts.identification import IdentificationAssessment, IdentificationStatus


def adapt_meta_design(record: dict[str, Any]) -> IdentificationAssessment:
    estimable = bool(record.get("estimable", False))
    status = IdentificationStatus.MODEL_DEPENDENT if estimable else IdentificationStatus.NON_IDENTIFIED
    return IdentificationAssessment(
        status=status,
        point_identified=False if not estimable else None,
        identified_set=tuple(record.get("identified_contrasts", ())),
        model_assumptions=tuple(record.get("assumptions", ())),
        limitations=("Numerical estimability does not establish causal identification or individual-level GxE (RES-INV-013/015).",),
    )
