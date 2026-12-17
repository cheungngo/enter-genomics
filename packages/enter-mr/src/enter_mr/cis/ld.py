"""MR-602: Local signed LD engine with eigenvalue auditing and provenance."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from enter_mr.ingest.harmonize import orient_signed_ld
from enter_mr.numerical.linalg import EigenAudit, audit_symmetric_matrix, canonical_sha256


@dataclass(frozen=True)
class LocalLDMatrix:
    matrix: np.ndarray
    variant_keys: tuple[str, ...]
    population: str
    sample_size: int
    genome_build: str
    matrix_kind: str = "signed_correlation"
    construction_method: str = "in_sample_or_external_panel"
    regularization: float = 0.0

    def __post_init__(self) -> None:
        if self.matrix_kind.lower() in ("r2", "r_squared", "squared", "unsigned"):
            raise ValueError("Squared LD (r^2) is prohibited in LocalLDMatrix (ENT306).")
        arr = np.asarray(self.matrix, dtype=np.float64)
        if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] != len(self.variant_keys):
            raise ValueError("LD matrix dimensions must match variant_keys length.")
        if self.sample_size <= 0:
            raise ValueError("LD reference sample_size must be positive.")

    def audit(self, *, neg_tol: float = -1e-6) -> EigenAudit:
        return audit_symmetric_matrix(self.matrix, neg_tol=neg_tol)

    def reorient(self, orientation: np.ndarray) -> LocalLDMatrix:
        oriented = orient_signed_ld(self.matrix, orientation, matrix_kind=self.matrix_kind)
        return LocalLDMatrix(
            matrix=oriented,
            variant_keys=self.variant_keys,
            population=self.population,
            sample_size=self.sample_size,
            genome_build=self.genome_build,
            matrix_kind=self.matrix_kind,
            construction_method=self.construction_method,
            regularization=self.regularization,
        )

    def to_metadata_dict(self) -> dict[str, Any]:
        aud = self.audit()
        return {
            "population": self.population,
            "sample_size": self.sample_size,
            "genome_build": self.genome_build,
            "n_variants": len(self.variant_keys),
            "matrix_digest": canonical_sha256(self.matrix),
            "matrix_kind": self.matrix_kind,
            "construction_method": self.construction_method,
            "regularization": self.regularization,
            "minimum_eigenvalue": aud.min_eigenvalue,
            "numerical_rank": aud.numerical_rank,
            "has_material_negative_eigenvalues": aud.has_material_negative_eigenvalues,
        }
