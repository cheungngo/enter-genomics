"""Adapter translating ENTER-TWAS isoform resolution records into FMAP-R5 ResolutionComparison."""

from __future__ import annotations

from typing import Any

from enter_fmap.resolution import ResolutionComparison, compare_identified_sets


def adapt_twas_resolution(record: dict[str, Any]) -> ResolutionComparison:
    return compare_identified_sets(
        target_id=str(record["target_id"]),
        coarse_observation_id=str(record["coarse_observation_id"]),
        fine_observation_id=str(record["fine_observation_id"]),
        coarse_identified_set=record.get("coarse_identified_set", ()),
        fine_identified_set=record.get("fine_identified_set", ()),
        common_parameter_space=bool(record.get("common_parameter_space", True)),
        additional_assumptions=record.get("additional_assumptions", ()),
        witness_ids=record.get("witness_ids", ()),
    )
