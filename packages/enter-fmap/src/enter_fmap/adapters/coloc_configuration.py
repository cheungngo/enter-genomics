"""Adapter translating ENTER-COLOC multi-layer configuration records into FMAP-R5 IdentificationAssessment."""

from __future__ import annotations

from typing import Any

from enter_fmap.contracts.identification import IdentificationAssessment, IdentificationStatus


def adapt_coloc_configuration(record: dict[str, Any]) -> IdentificationAssessment:
    compat = tuple(record.get("compatible_explanations", ()))
    if len(compat) > 1:
        status = IdentificationStatus.PARTIALLY_IDENTIFIED
        point = False
    elif len(compat) == 1 and record.get("ordering_identified", False):
        status = IdentificationStatus.MODEL_DEPENDENT
        point = None
    else:
        status = IdentificationStatus.INCONCLUSIVE
        point = None
    return IdentificationAssessment(
        status=status,
        point_identified=point,
        identified_set=compat,
        model_assumptions=tuple(record.get("assumptions", ())),
        limitations=("Multi-layer association compatibility does not certify directed causal ordering (RES-INV-010).",),
    )
