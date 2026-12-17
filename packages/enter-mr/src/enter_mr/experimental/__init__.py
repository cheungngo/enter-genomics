"""Section 23: ADR-005 quarantined experimental namespace.

All experimental outputs are wrapped in ExperimentalResult(promotable=False) and
cannot automatically contribute to production adjudication (ENT334, MT-071).
"""

from __future__ import annotations

from typing import Any

import numpy as np

from enter_mr.contracts.results import ExperimentalResult
from enter_mr.sensitivity.frontier import compute_pleiotropy_frontier


def experimental_gxe_sensitivity_audit(
    instrument: np.ndarray,
    exposure: np.ndarray,
    modifier: np.ndarray,
) -> ExperimentalResult:
    """MR-903: Experimental GxE interaction sensitivity check for doubly-ranked nonlinear MR."""
    g = np.asarray(instrument, dtype=np.float64)
    x = np.asarray(exposure, dtype=np.float64)
    m = np.asarray(modifier, dtype=np.float64)
    X = np.column_stack([np.ones_like(g), g, m, g * m])
    coef, *_ = np.linalg.lstsq(X, x, rcond=None)
    interaction_effect = float(coef[3])
    status = "EFFECT_MODIFICATION_DETECTED" if abs(interaction_effect) > 0.05 else "RANK_PRESERVATION_UNRESOLVED"
    return ExperimentalResult(
        result={
            "interaction_coef": interaction_effect,
            "status": status,
            "note": "Nonsignificant measured interaction does NOT prove rank preservation.",
        },
        method_id="experimental.nonlinear_gxe",
        promotable=False,
        validation_status="experimental",
        unresolved_obligations=("OBL-07: unmeasured effect modifiers remain untested",),
    )


def experimental_partial_identification(
    gamma: np.ndarray,
    Gamma: np.ndarray,
    delta: float,
) -> ExperimentalResult:
    """Quarantined partial-identification wrapper around EPSF."""
    frontier = compute_pleiotropy_frontier(gamma, Gamma, delta)
    return ExperimentalResult(
        result=frontier,
        method_id="experimental.partial_identification",
        promotable=False,
        validation_status="experimental",
        unresolved_obligations=("OBL-01: statistical confidence region separate from deterministic sensitivity set",),
    )


__all__ = [
    "ExperimentalResult",
    "experimental_gxe_sensitivity_audit",
    "experimental_partial_identification",
]
