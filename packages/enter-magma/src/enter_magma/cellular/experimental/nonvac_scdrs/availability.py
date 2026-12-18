"""ATLAS-R2 incomplete weighted target assessment (observed zero vs missing)."""
from __future__ import annotations
from typing import Any, Sequence


def assess_incomplete_weighted_target(
    values: Sequence[float | None],
    weights: Sequence[float],
) -> dict[str, Any]:
    """Separate observed-only average from unidentifiable full-feature target (Section 9.5)."""
    if len(values) != len(weights) or not values:
        raise ValueError("values and weights must be non-empty and equal length.")
    n_missing = sum(1 for v in values if v is None)
    obs_pairs = [(float(v), float(w)) for v, w in zip(values, weights) if v is not None]
    obs_w_sum = sum(w for _, w in obs_pairs)
    obs_avg = (sum(v * w for v, w in obs_pairs) / obs_w_sum) if obs_w_sum > 0 else None
    if n_missing == 0:
        status = "COMPLETE_TARGET_OBSERVED"
    elif obs_pairs:
        status = "TARGET_PARTIALLY_IDENTIFIED"
    else:
        status = "TARGET_UNIDENTIFIED"
    return {
        "n_total": len(values),
        "n_observed": len(obs_pairs),
        "n_missing": n_missing,
        "observed_weighted_average": obs_avg,
        "full_target_value": obs_avg if n_missing == 0 else None,
        "target_status": status,
        "bar_increment": 0,
    }
