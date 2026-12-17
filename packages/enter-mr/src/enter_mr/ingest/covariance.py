"""MR-702 & MR-407: Sample-overlap-aware joint association covariance contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np

from enter_mr.numerical.linalg import audit_symmetric_matrix, canonical_sha256


class CovarianceKind(str, Enum):
    DENSE = "dense"
    BLOCK_DIAGONAL = "block_diagonal"
    KRONECKER = "kronecker"
    EMPIRICAL = "empirical"
    REGISTERED_INDEPENDENCE = "registered_independence"
    EXPLORATORY_UNKNOWN_OVERLAP = "exploratory_unknown_overlap"


class CovarianceOrigin(str, Enum):
    """MR-407: Distinguishes verified independence from declared assumptions and unknown overlap."""

    VERIFIED_INDEPENDENCE = "verified_independence"
    DECLARED_ASSUMPTION = "declared_assumption"
    EMPIRICALLY_ESTIMATED = "empirically_estimated"
    REFERENCE_APPROXIMATION = "reference_approximation"
    SENSITIVITY_SCENARIO = "sensitivity_scenario"
    UNKNOWN = "unknown"


class UnknownOverlapPolicy(str, Enum):
    """MR-407: Explicit policies when exposure-outcome sample overlap is unknown."""

    FAIL_CLOSED = "fail_closed"
    RESTRICT_INTERPRETATION = "restrict_interpretation"
    REGISTERED_SENSITIVITY_ANALYSIS = "registered_sensitivity_analysis"


@dataclass(frozen=True)
class JointAssociationCovariance:
    """Explicit covariance structure for (gamma_hat, Gamma_hat) with provenance (MR-407)."""

    kind: CovarianceKind
    sigma_x: np.ndarray
    sigma_y: np.ndarray
    sigma_xy: np.ndarray | None = None
    origin: CovarianceOrigin = CovarianceOrigin.DECLARED_ASSUMPTION
    provenance: str = ""
    validity_domain: str = ""

    def __post_init__(self) -> None:
        sx = np.asarray(self.sigma_x, dtype=np.float64)
        sy = np.asarray(self.sigma_y, dtype=np.float64)
        audit_symmetric_matrix(sx)
        audit_symmetric_matrix(sy)
        if self.sigma_xy is not None:
            sxy = np.asarray(self.sigma_xy, dtype=np.float64)
            if sxy.shape != (sx.shape[0], sy.shape[0]):
                raise ValueError(
                    f"sigma_xy shape {sxy.shape} incompatible with sigma_x {sx.shape} and sigma_y {sy.shape}"
                )

    def residual_variance(self, theta: float) -> np.ndarray:
        """Compute Var(Gamma_hat - theta * gamma_hat) = Sigma_Y + theta^2 Sigma_X - theta (Sigma_XY + Sigma_YX)."""
        sy = np.asarray(self.sigma_y, dtype=np.float64)
        sx = np.asarray(self.sigma_x, dtype=np.float64)
        if self.sigma_xy is not None:
            sxy = np.asarray(self.sigma_xy, dtype=np.float64)
            cross = sxy + sxy.T
        else:
            cross = np.zeros_like(sy)
        return sy + (theta ** 2) * sx - theta * cross

    @classmethod
    def independent_diagonal(
        cls,
        se_x: np.ndarray,
        se_y: np.ndarray,
        *,
        rho_xy: float = 0.0,
        origin: CovarianceOrigin = CovarianceOrigin.DECLARED_ASSUMPTION,
        provenance: str = "declared_independence_diagonal",
    ) -> JointAssociationCovariance:
        sx = np.diag(np.asarray(se_x, dtype=np.float64) ** 2)
        sy = np.diag(np.asarray(se_y, dtype=np.float64) ** 2)
        sxy = (
            np.diag(rho_xy * np.asarray(se_x, dtype=np.float64) * np.asarray(se_y, dtype=np.float64))
            if rho_xy != 0.0
            else np.zeros_like(sy)
        )
        kind = (
            CovarianceKind.EXPLORATORY_UNKNOWN_OVERLAP
            if origin == CovarianceOrigin.UNKNOWN
            else CovarianceKind.REGISTERED_INDEPENDENCE
        )
        domain = (
            "exploratory_unknown_overlap_unverified_independence"
            if origin == CovarianceOrigin.UNKNOWN
            else "independent_instruments_only"
        )
        return cls(
            kind=kind,
            sigma_x=sx,
            sigma_y=sy,
            sigma_xy=sxy,
            origin=origin,
            provenance=provenance,
            validity_domain=domain,
        )

    @classmethod
    def from_signed_ld(
        cls,
        se_x: np.ndarray,
        se_y: np.ndarray,
        signed_ld: np.ndarray,
        *,
        rho_xy: float = 0.0,
        origin: CovarianceOrigin = CovarianceOrigin.REFERENCE_APPROXIMATION,
        provenance: str = "signed_ld_kronecker",
    ) -> JointAssociationCovariance:
        R = np.asarray(signed_ld, dtype=np.float64)
        sx_vec = np.asarray(se_x, dtype=np.float64)
        sy_vec = np.asarray(se_y, dtype=np.float64)
        sx = np.outer(sx_vec, sx_vec) * R
        sy = np.outer(sy_vec, sy_vec) * R
        sxy = rho_xy * np.outer(sx_vec, sy_vec) * R
        return cls(
            kind=CovarianceKind.KRONECKER,
            sigma_x=sx,
            sigma_y=sy,
            sigma_xy=sxy,
            origin=origin,
            provenance=provenance,
            validity_domain="correlated_instruments_under_verified_signed_ld",
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind.value,
            "origin": self.origin.value,
            "verified_independence": self.origin == CovarianceOrigin.VERIFIED_INDEPENDENCE,
            "sigma_x_shape": list(self.sigma_x.shape),
            "sigma_y_shape": list(self.sigma_y.shape),
            "sigma_x_digest": canonical_sha256(self.sigma_x),
            "sigma_y_digest": canonical_sha256(self.sigma_y),
            "sigma_xy_digest": canonical_sha256(self.sigma_xy) if self.sigma_xy is not None else None,
            "provenance": self.provenance,
            "validity_domain": self.validity_domain,
        }
