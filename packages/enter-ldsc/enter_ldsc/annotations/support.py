"""Separate annotation support from weighted mass and effective concentration (ATLAS-INV-020)."""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Sequence


@dataclass(frozen=True, slots=True)
class AnnotationSupportMassReport:
    n_snps: int
    support_count: int
    weighted_mass: float
    effective_support: float
    is_constant: bool


def compute_support_and_mass(weights: Sequence[float], *, eps: float = 1e-12) -> AnnotationSupportMassReport:
    vals = [float(x) for x in weights]
    if not vals or any(not isfinite(v) for v in vals):
        raise ValueError("weights must be non-empty and finite.")
    support = sum(1 for v in vals if abs(v) > eps)
    mass = sum(vals)
    abs_sum = sum(abs(v) for v in vals)
    if abs_sum > eps:
        probs = [abs(v) / abs_sum for v in vals]
        hhi = sum(p * p for p in probs)
        eff = 1.0 / hhi if hhi > 0.0 else 0.0
    else:
        eff = 0.0
    return AnnotationSupportMassReport(
        n_snps=len(vals),
        support_count=support,
        weighted_mass=mass,
        effective_support=eff,
        is_constant=(max(vals) - min(vals)) <= eps,
    )
