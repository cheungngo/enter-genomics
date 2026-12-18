"""ATLAS-R1 deterministic grounded summary formatter."""
from __future__ import annotations
from typing import Any


def render_boundary_gsmap_summary(report: dict[str, Any]) -> str:
    return (
        "## Spatial localization assessment\n\n"
        "Research program: ATLAS-R1 (Boundary-gsMap)\n"
        "Scientific status: EXPERIMENTAL (BAR_INCREMENT = 0)\n"
        f"Direct cross-boundary observations: {report.get('n_direct_crossing', 'UNAVAILABLE')}\n"
        "Unique biological attribution has not been established. No causal or clinical promotion is permitted.\n"
    )
