"""Incompatible molecular effect types preventing prediction-weight misuse (ENTER-SIS 3.1 / PLAN-002).

Molecular prediction weights (e.g., MASHR / PrediXcan) are NOT marginal QTL
effects and must never be supplied to Mendelian randomization or colocalization
interfaces, even if a caller synthesizes artificial standard errors.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from enter_genomics.contracts.guards import ScientificInvariantError


@dataclass(frozen=True)
class MarginalQTL:
    """Empirical marginal eQTL/sQTL/pQTL summary statistic eligible for MR and colocalization."""

    variant_id: str
    beta: float
    standard_error: float
    effect_allele: str
    other_allele: str
    sample_size: int
    provenance_id: str
    qtl_type: str = "eQTL"
    is_synthetic: bool = False

    def __post_init__(self) -> None:
        if not self.variant_id.strip() or not self.provenance_id.strip():
            raise ScientificInvariantError("MOL-001", "MarginalQTL requires non-empty variant_id and provenance_id.")
        if not math.isfinite(self.beta) or not math.isfinite(self.standard_error) or self.standard_error <= 0.0:
            raise ScientificInvariantError("MOL-002", "MarginalQTL requires finite beta and strictly positive standard_error.")
        if self.sample_size <= 0:
            raise ScientificInvariantError("MOL-003", f"MarginalQTL requires positive sample_size; got {self.sample_size}.")
        if not self.effect_allele.strip() or not self.other_allele.strip():
            raise ScientificInvariantError("MOL-004", "MarginalQTL requires explicit effect_allele and other_allele.")

    @property
    def z_score(self) -> float:
        return self.beta / self.standard_error

    @property
    def f_statistic(self) -> float:
        z = self.z_score
        return z * z


@dataclass(frozen=True)
class MolecularPredictionWeight:
    """Joint/regularized molecular prediction weight (e.g., MASHR) eligible for TWAS only."""

    variant_id: str
    weight: float
    model_id: str
    training_cohort_id: str
    covariance_id: str

    def __post_init__(self) -> None:
        if not self.variant_id.strip() or not self.model_id.strip() or not self.covariance_id.strip():
            raise ScientificInvariantError(
                "MOL-010",
                "MolecularPredictionWeight requires non-empty variant_id, model_id, and covariance_id.",
            )
        if not math.isfinite(self.weight):
            raise ScientificInvariantError("MOL-011", "MolecularPredictionWeight.weight must be finite.")


def require_marginal_qtl_for_mr_or_coloc(
    record: Any,
    *,
    analysis_kind: str = "MR",
    allow_synthetic_validation: bool = False,
) -> MarginalQTL:
    """Reject MolecularPredictionWeight or synthetic empirical uncertainty in MR/colocalization."""
    if isinstance(record, MolecularPredictionWeight):
        raise ScientificInvariantError(
            "PLAN-002",
            f"MolecularPredictionWeight ({record.model_id}) cannot be used as a marginal QTL input for {analysis_kind}. "
            "Prediction weights are eligible for TWAS with covariance only.",
        )
    if not isinstance(record, MarginalQTL):
        raise ScientificInvariantError(
            "PLAN-002",
            f"{analysis_kind} requires a verified MarginalQTL instance; received {type(record).__name__}.",
        )
    if record.is_synthetic and not allow_synthetic_validation:
        raise ScientificInvariantError(
            "PLAN-002",
            f"Synthetic MarginalQTL ({record.provenance_id}) is restricted to validation benchmarks and "
            f"cannot enter empirical {analysis_kind} results.",
        )
    return record


def detect_fabricated_weight_se(betas: list[float], ses: list[float], *, tol: float = 1e-6) -> bool:
    """Detect constant |beta/se| == 4.0 (F == 16) signature of fabricated MASHR weight SEs."""
    if len(betas) != len(ses) or len(betas) < 2:
        return False
    ratios: list[float] = []
    for b, s in zip(betas, ses):
        if s <= 0 or not (math.isfinite(b) and math.isfinite(s)):
            return False
        if abs(b) > 0:
            ratios.append(abs(b / s))
    if len(ratios) < 2:
        return False
    return all(abs(r - 4.0) <= tol for r in ratios)
