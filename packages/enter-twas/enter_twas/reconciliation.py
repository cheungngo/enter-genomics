"""TWAS Predictor Reconciliation & Covariance-Aware Attainable Bounds (ENTER-SIS 4.0 / Section 4.2).

Corrects the invalid cis-ceiling assumption |Z_TWAS| <= max_j |z_j|:
For standardized Z_TWAS = (w^T z) / sqrt(w^T R w) with nonsingular R,
the valid Cauchy-Schwarz attainable bound is |Z_TWAS| <= sqrt(z^T R^{-1} z).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np


class ReconciliationOutcome(str, Enum):
    SINGLE_SNP_CONSISTENT = "SINGLE_SNP_CONSISTENT"
    SINGLE_SNP_INCONSISTENCY = "SINGLE_SNP_INCONSISTENCY"
    MULTISNP_ATTAINABLE = "MULTISNP_ATTAINABLE"
    MODEL_IDENTITY_UNVERIFIED = "MODEL_IDENTITY_UNVERIFIED"
    INCOMPLETE_WEIGHT_COVERAGE = "INCOMPLETE_WEIGHT_COVERAGE"
    COVARIANCE_UNAVAILABLE = "COVARIANCE_UNAVAILABLE"
    NUMERICAL_DISCREPANCY = "NUMERICAL_DISCREPANCY"
    NOT_COMPARABLE = "NOT_COMPARABLE"


@dataclass(frozen=True)
class TWASReconciliationResult:
    reported_z: float
    reconstructed_z: float | None
    attainable_bound: float | None
    max_single_snp_abs_z: float | None
    weight_coverage: float
    n_model_snps: int
    outcome: ReconciliationOutcome
    detail: str
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "reported_z": self.reported_z,
            "reconstructed_z": self.reconstructed_z,
            "attainable_bound": self.attainable_bound,
            "max_single_snp_abs_z": self.max_single_snp_abs_z,
            "weight_coverage": self.weight_coverage,
            "n_model_snps": self.n_model_snps,
            "outcome": self.outcome.value,
            "detail": self.detail,
            "bar_increment": self.bar_increment,
        }


def compute_twas_z(weights: Sequence[float], z_snps: Sequence[float], R: np.ndarray) -> float:
    """Compute standardized Z_TWAS = (w^T z) / sqrt(w^T R w)."""
    w = np.asarray(weights, dtype=float)
    z = np.asarray(z_snps, dtype=float)
    R_arr = np.asarray(R, dtype=float)
    denom = float(w @ R_arr @ w)
    if denom <= 0.0 or not np.isfinite(denom):
        raise ValueError("Quadratic form w^T R w must be strictly positive and finite.")
    return float((w @ z) / np.sqrt(denom))


def compute_cauchy_schwarz_bound(
    z_snps: Sequence[float],
    R: np.ndarray,
    *,
    ridge: float = 0.0,
) -> float:
    """Compute covariance-aware Cauchy-Schwarz bound sqrt(z^T (R + ridge*I)^{-1} z)."""
    z = np.asarray(z_snps, dtype=float)
    R_arr = np.asarray(R, dtype=float)
    if R_arr.ndim != 2 or R_arr.shape != (z.size, z.size):
        raise ValueError("R must be square with dimension matching len(z_snps).")
    R_reg = R_arr + float(ridge) * np.eye(z.size)
    eigvals = np.linalg.eigvalsh(R_reg)
    if np.min(eigvals) <= 1e-10:
        raise ValueError("Covariance/LD matrix R is singular or non-positive-definite; supply positive ridge.")
    sol = np.linalg.solve(R_reg, z)
    quad = float(z @ sol)
    return float(np.sqrt(max(0.0, quad)))


def reconcile_twas_statistic(
    *,
    reported_z: float,
    weights: Sequence[float] | None,
    z_snps: Sequence[float],
    R: np.ndarray | None,
    model_identity_verified: bool = True,
    weight_coverage: float = 1.0,
    ridge: float = 0.0,
    tol: float = 1e-3,
) -> TWASReconciliationResult:
    """Audit a reported TWAS Z-score without applying the invalid |Z_TWAS| <= max_j |z_j| ceiling."""
    z = np.asarray(z_snps, dtype=float)
    n_snps = int(z.size)
    max_abs_z = float(np.max(np.abs(z))) if n_snps > 0 else None

    if not model_identity_verified:
        return TWASReconciliationResult(
            reported_z=float(reported_z),
            reconstructed_z=None,
            attainable_bound=None,
            max_single_snp_abs_z=max_abs_z,
            weight_coverage=float(weight_coverage),
            n_model_snps=n_snps,
            outcome=ReconciliationOutcome.MODEL_IDENTITY_UNVERIFIED,
            detail="Original prediction model identity is unverified; discrepancy remains unreconciled.",
        )

    if weight_coverage < 1.0 - 1e-9:
        return TWASReconciliationResult(
            reported_z=float(reported_z),
            reconstructed_z=None,
            attainable_bound=None,
            max_single_snp_abs_z=max_abs_z,
            weight_coverage=float(weight_coverage),
            n_model_snps=n_snps,
            outcome=ReconciliationOutcome.INCOMPLETE_WEIGHT_COVERAGE,
            detail=f"Only {weight_coverage:.1%} of model weights were matched; cannot declare impossibility.",
        )

    if n_snps == 1:
        reconstructed = float(z[0]) if weights is None else float(np.sign(weights[0]) * z[0])
        if abs(abs(reported_z) - abs(z[0])) <= tol:
            return TWASReconciliationResult(
                reported_z=float(reported_z),
                reconstructed_z=reconstructed,
                attainable_bound=abs(float(z[0])),
                max_single_snp_abs_z=max_abs_z,
                weight_coverage=1.0,
                n_model_snps=1,
                outcome=ReconciliationOutcome.SINGLE_SNP_CONSISTENT,
                detail="Single-SNP predictor |Z_TWAS| matches aligned |z_SNP|.",
            )
        return TWASReconciliationResult(
            reported_z=float(reported_z),
            reconstructed_z=reconstructed,
            attainable_bound=abs(float(z[0])),
            max_single_snp_abs_z=max_abs_z,
            weight_coverage=1.0,
            n_model_snps=1,
            outcome=ReconciliationOutcome.SINGLE_SNP_INCONSISTENCY,
            detail=f"Single-SNP |Z_TWAS|={abs(reported_z):.4f} differs from aligned |z_SNP|={abs(z[0]):.4f}.",
        )

    if R is None:
        return TWASReconciliationResult(
            reported_z=float(reported_z),
            reconstructed_z=None,
            attainable_bound=None,
            max_single_snp_abs_z=max_abs_z,
            weight_coverage=float(weight_coverage),
            n_model_snps=n_snps,
            outcome=ReconciliationOutcome.COVARIANCE_UNAVAILABLE,
            detail="LD covariance matrix R is unavailable; multi-SNP attainable bound cannot be certified.",
        )

    bound = compute_cauchy_schwarz_bound(z, R, ridge=ridge)
    reconstructed = compute_twas_z(weights, z, R) if weights is not None else None

    if abs(reported_z) <= bound + tol:
        return TWASReconciliationResult(
            reported_z=float(reported_z),
            reconstructed_z=reconstructed,
            attainable_bound=bound,
            max_single_snp_abs_z=max_abs_z,
            weight_coverage=1.0,
            n_model_snps=n_snps,
            outcome=ReconciliationOutcome.MULTISNP_ATTAINABLE,
            detail=f"|Z_TWAS|={abs(reported_z):.4f} lies within Cauchy-Schwarz bound {bound:.4f} (max|z|={max_abs_z:.4f}).",
        )

    return TWASReconciliationResult(
        reported_z=float(reported_z),
        reconstructed_z=reconstructed,
        attainable_bound=bound,
        max_single_snp_abs_z=max_abs_z,
        weight_coverage=1.0,
        n_model_snps=n_snps,
        outcome=ReconciliationOutcome.NUMERICAL_DISCREPANCY,
        detail=f"|Z_TWAS|={abs(reported_z):.4f} exceeds covariance-aware bound {bound:.4f}; investigate build/sample/model mismatch.",
    )
