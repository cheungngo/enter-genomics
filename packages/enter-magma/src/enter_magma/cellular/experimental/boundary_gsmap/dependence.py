"""ATLAS-R1 spatial dependence and repeated-evidence tracking."""
from __future__ import annotations
from typing import Any


def summarize_spatial_dependence(*, n_spots: int, n_donors: int, n_gwas: int) -> dict[str, Any]:
    return {
        "n_spots": n_spots,
        "n_donors": n_donors,
        "n_gwas": n_gwas,
        "marginal_calibration": "NOT_ASSESSED",
        "joint_calibration": "NOT_ASSESSED",
        "independent_genetic_replication": "NOT_ESTABLISHED" if n_gwas < 2 else "CANDIDATE",
    }
