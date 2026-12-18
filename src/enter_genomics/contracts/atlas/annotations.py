"""ATLAS-R5 continuous and binary annotation contracts separating support from weighted mass."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from typing import Any, Sequence


class AnnotationRepresentationFamily(StrEnum):
    BINARY_MEMBERSHIP = "BINARY_MEMBERSHIP"
    CONTINUOUS_NONNEGATIVE = "CONTINUOUS_NONNEGATIVE"
    CONTINUOUS_SIGNED = "CONTINUOUS_SIGNED"
    ORDINAL = "ORDINAL"
    PROBABILISTIC_MEMBERSHIP = "PROBABILISTIC_MEMBERSHIP"
    DISTANCE_WEIGHTED = "DISTANCE_WEIGHTED"
    MODEL_DERIVED = "MODEL_DERIVED"
    COMPOSITE = "COMPOSITE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class AnnotationSupportVsMass:
    """Explicit separation of positive-entry support from weighted annotation mass (ATLAS-INV-020)."""

    n_total: int
    support_count: int
    support_fraction: float
    weighted_mass: float
    effective_support_hhi: float
    max_weight: float
    is_constant: bool

    @classmethod
    def from_weights(cls, weights: Sequence[float], *, eps: float = 1e-12) -> AnnotationSupportVsMass:
        vals = [float(x) for x in weights]
        if not vals:
            raise ValueError("Annotation weights must be non-empty.")
        if any(not isfinite(v) for v in vals):
            raise ValueError("Annotation weights must be finite.")
        n = len(vals)
        support = sum(1 for v in vals if abs(v) > eps)
        abs_sum = sum(abs(v) for v in vals)
        mass = sum(vals)
        if abs_sum > eps:
            probs = [abs(v) / abs_sum for v in vals]
            hhi = sum(p * p for p in probs)
            eff_support = 1.0 / hhi if hhi > 0.0 else 0.0
        else:
            eff_support = 0.0
        is_const = (max(vals) - min(vals)) <= eps
        return cls(
            n_total=n,
            support_count=support,
            support_fraction=support / n,
            weighted_mass=mass,
            effective_support_hhi=eff_support,
            max_weight=max(abs(v) for v in vals),
            is_constant=is_const,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_total": self.n_total,
            "support_count": self.support_count,
            "support_fraction": self.support_fraction,
            "weighted_mass": self.weighted_mass,
            "effective_support_hhi": self.effective_support_hhi,
            "max_weight": self.max_weight,
            "is_constant": self.is_constant,
        }


@dataclass(frozen=True, slots=True)
class ContinuousAnnotationContract:
    """Versioned continuous annotation descriptor preserving target and normalization semantics (ATLAS-INV-022)."""

    annotation_id: str
    representation_family: AnnotationRepresentationFamily
    target_functional: str
    transformation_identity: str
    normalization_convention: str
    selection_independence: str = "unknown"
    regularity_bound: float | None = None
    baseline_model_id: str | None = None

    def __post_init__(self) -> None:
        if not self.annotation_id.strip() or not self.target_functional.strip():
            raise ValueError("annotation_id and target_functional are required.")
        if self.representation_family != AnnotationRepresentationFamily.BINARY_MEMBERSHIP:
            if not self.normalization_convention.strip():
                raise ValueError(
                    "ATLAS-INV-022 violation: non-binary annotations must declare normalization_convention."
                )
