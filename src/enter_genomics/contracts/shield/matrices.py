"""SHIELD-R5 Spectral-Cert matrix numerical assessment, inertia, and spectral perturbation contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np

from enter_genomics.contracts.variants import MatrixCertificate, MatrixKind, matrix_sha256
from enter_genomics.version import BAR_INCREMENT


class RegularizationKind(str, Enum):
    RAW_OBSERVED_MATRIX = "RAW_OBSERVED_MATRIX"
    FIXED_DIAGONAL_ADJUSTMENT = "FIXED_DIAGONAL_ADJUSTMENT"
    LEDOIT_WOLF_COVARIANCE = "LEDOIT_WOLF_COVARIANCE"
    DECLARED_LINEAR_SHRINKAGE = "DECLARED_LINEAR_SHRINKAGE"
    HIGHAM_NEAREST_CORRELATION = "HIGHAM_NEAREST_CORRELATION"
    SPECTRAL_TRUNCATION = "SPECTRAL_TRUNCATION"
    TRUNCATED_PSEUDOINVERSE = "TRUNCATED_PSEUDOINVERSE"
    REFERENCE_DERIVED_APPROXIMATION = "REFERENCE_DERIVED_APPROXIMATION"


class MatrixNumericalError(ValueError):
    """Raised when a mandatory matrix numerical invariant is violated."""


@dataclass(frozen=True, slots=True)
class MatrixInertiaWitness:
    positive: int
    negative: int
    zero: int
    tolerance: float

    @property
    def positive_definite(self) -> bool:
        return self.negative == 0 and self.zero == 0 and self.positive > 0

    @property
    def positive_semidefinite(self) -> bool:
        return self.negative == 0

    @property
    def indefinite(self) -> bool:
        return self.negative > 0

    @property
    def singular(self) -> bool:
        return self.zero > 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "positive": self.positive,
            "negative": self.negative,
            "zero": self.zero,
            "tolerance": self.tolerance,
            "positive_definite": self.positive_definite,
            "positive_semidefinite": self.positive_semidefinite,
            "indefinite": self.indefinite,
            "singular": self.singular,
        }


@dataclass(frozen=True, slots=True)
class MatrixNumericalAssessment:
    matrix_id: str
    matrix_role: str
    dimension: int
    finite: bool
    symmetric: bool
    symmetry_max_diff: float
    rank: int
    inertia: MatrixInertiaWitness
    min_eigenvalue: float | None
    max_eigenvalue: float | None
    condition_number: float | None
    inverse_available: bool
    singular: bool
    invalid: bool
    scientific_validity: str = "NOT_ASSESSED"
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/MatrixNumericalAssessmentV1",
            "matrix_id": self.matrix_id,
            "matrix_role": self.matrix_role,
            "original": {
                "dimension": self.dimension,
                "finite": self.finite,
                "symmetric": self.symmetric,
                "symmetry_max_diff": self.symmetry_max_diff,
                "rank": self.rank,
                "inertia": self.inertia.to_dict(),
                "min_eigenvalue": self.min_eigenvalue,
                "max_eigenvalue": self.max_eigenvalue,
                "condition_number": self.condition_number,
                "positive_definite": self.inertia.positive_definite,
                "positive_semidefinite": self.inertia.positive_semidefinite,
            },
            "interpretation": {
                "singular": self.singular,
                "invalid": self.invalid,
                "inverse_available": self.inverse_available,
                "scientific_validity": self.scientific_validity,
            },
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class MatrixTransformationWitness:
    parent_matrix_id: str
    derived_matrix_id: str
    parent_sha256: str
    derived_sha256: str
    regularization_kind: RegularizationKind
    spectral_perturbation_norm_2: float
    frobenius_perturbation_norm: float
    parent_inertia: MatrixInertiaWitness
    derived_inertia: MatrixInertiaWitness
    parameters: tuple[tuple[str, Any], ...] = ()
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/MatrixTransformationWitnessV1",
            "parent_matrix_id": self.parent_matrix_id,
            "derived_matrix_id": self.derived_matrix_id,
            "parent_sha256": self.parent_sha256,
            "derived_sha256": self.derived_sha256,
            "regularization_kind": self.regularization_kind.value,
            "spectral_perturbation_norm_2": self.spectral_perturbation_norm_2,
            "frobenius_perturbation_norm": self.frobenius_perturbation_norm,
            "parent_inertia": self.parent_inertia.to_dict(),
            "derived_inertia": self.derived_inertia.to_dict(),
            "parameters": dict(self.parameters),
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True, slots=True)
class SpectralTruncationAssessment:
    matrix_id: str
    full_dimension: int
    retained_rank: int
    retained_trace_fraction: float
    operator_norm_loss: float
    target_quadratic_full: float | None = None
    target_quadratic_retained: float | None = None
    target_relative_loss: float | None = None
    weyl_quadratic_bound: float | None = None
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/SpectralTruncationAssessmentV1",
            "matrix_id": self.matrix_id,
            "full_dimension": self.full_dimension,
            "retained_rank": self.retained_rank,
            "retained_trace_fraction": self.retained_trace_fraction,
            "operator_norm_loss": self.operator_norm_loss,
            "target_quadratic_full": self.target_quadratic_full,
            "target_quadratic_retained": self.target_quadratic_retained,
            "target_relative_loss": self.target_relative_loss,
            "weyl_quadratic_bound": self.weyl_quadratic_bound,
            "bar_increment": self.bar_increment,
        }


def assess_matrix_numerics(
    matrix: np.ndarray,
    *,
    matrix_id: str,
    matrix_role: str = "correlation",
    tol: float = 1e-10,
    symmetry_tol: float = 1e-8,
    require_finite: bool = False,
) -> MatrixNumericalAssessment:
    """Assess numerical validity, rank, inertia, and conditioning separately from MatrixCertificate."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] == 0:
        raise MatrixNumericalError(f"Expected non-empty square 2D matrix, got shape {arr.shape}.")
    n = int(arr.shape[0])
    finite = bool(np.all(np.isfinite(arr)))
    if not finite:
        if require_finite:
            raise MatrixNumericalError(f"Matrix {matrix_id!r} contains non-finite entries.")
        inertia = MatrixInertiaWitness(positive=0, negative=0, zero=n, tolerance=tol)
        return MatrixNumericalAssessment(
            matrix_id=matrix_id,
            matrix_role=matrix_role,
            dimension=n,
            finite=False,
            symmetric=False,
            symmetry_max_diff=float("nan"),
            rank=0,
            inertia=inertia,
            min_eigenvalue=None,
            max_eigenvalue=None,
            condition_number=None,
            inverse_available=False,
            singular=True,
            invalid=True,
        )

    sym_diff = float(np.max(np.abs(arr - arr.T)))
    symmetric = sym_diff <= symmetry_tol
    sym_part = 0.5 * (arr + arr.T)
    eigs = np.linalg.eigvalsh(sym_part)
    n_pos = int(np.sum(eigs > tol))
    n_neg = int(np.sum(eigs < -tol))
    n_zero = n - n_pos - n_neg
    inertia = MatrixInertiaWitness(positive=n_pos, negative=n_neg, zero=n_zero, tolerance=tol)
    rank = n_pos + n_neg
    min_eig = float(eigs[0])
    max_eig = float(eigs[-1])
    cond: float | None = None
    if inertia.positive_definite:
        cond = float(max_eig / min_eig)
    elif rank == n and np.min(np.abs(eigs)) > tol:
        cond = float(np.max(np.abs(eigs)) / np.min(np.abs(eigs)))

    # Singular PSD LD is NOT automatically invalid (SHIELD-INV-003); indefinite correlation IS flagged invalid
    invalid = (not symmetric) or (matrix_role in {"correlation", "covariance", "signed_ld_r"} and inertia.indefinite)
    return MatrixNumericalAssessment(
        matrix_id=matrix_id,
        matrix_role=matrix_role,
        dimension=n,
        finite=True,
        symmetric=symmetric,
        symmetry_max_diff=sym_diff,
        rank=rank,
        inertia=inertia,
        min_eigenvalue=min_eig,
        max_eigenvalue=max_eig,
        condition_number=cond,
        inverse_available=bool(inertia.positive_definite or (rank == n and not invalid)),
        singular=inertia.singular,
        invalid=invalid,
    )


def apply_declared_regularization(
    matrix: np.ndarray,
    *,
    matrix_id: str,
    kind: RegularizationKind,
    ridge: float = 0.0,
    shrinkage: float = 0.0,
    matrix_role: str = "correlation",
) -> tuple[np.ndarray, MatrixTransformationWitness]:
    """Create a distinct derived matrix without mutating the original matrix (SHIELD-INV-002)."""
    orig = np.asarray(matrix, dtype=np.float64).copy()
    parent_assess = assess_matrix_numerics(orig, matrix_id=matrix_id, matrix_role=matrix_role, require_finite=True)
    n = orig.shape[0]
    if kind == RegularizationKind.FIXED_DIAGONAL_ADJUSTMENT:
        if ridge < 0.0:
            raise MatrixNumericalError("ridge adjustment must be non-negative.")
        derived = orig + ridge * np.eye(n, dtype=np.float64)
        params: tuple[tuple[str, Any], ...] = (("ridge", float(ridge)),)
    elif kind == RegularizationKind.DECLARED_LINEAR_SHRINKAGE:
        if not (0.0 <= shrinkage <= 1.0):
            raise MatrixNumericalError("shrinkage must lie in [0, 1].")
        derived = (1.0 - shrinkage) * orig + shrinkage * np.eye(n, dtype=np.float64)
        params = (("shrinkage", float(shrinkage)),)
    else:
        raise MatrixNumericalError(f"Unsupported direct regularization kind: {kind.value}")

    derived_id = f"{matrix_id}:{kind.value.lower()}"
    derived_assess = assess_matrix_numerics(derived, matrix_id=derived_id, matrix_role=matrix_role, require_finite=True)
    diff = derived - orig
    norm2 = float(np.linalg.norm(diff, ord=2))
    normf = float(np.linalg.norm(diff, ord="fro"))
    witness = MatrixTransformationWitness(
        parent_matrix_id=matrix_id,
        derived_matrix_id=derived_id,
        parent_sha256=matrix_sha256(orig),
        derived_sha256=matrix_sha256(derived),
        regularization_kind=kind,
        spectral_perturbation_norm_2=norm2,
        frobenius_perturbation_norm=normf,
        parent_inertia=parent_assess.inertia,
        derived_inertia=derived_assess.inertia,
        parameters=params,
    )
    return derived, witness


def assess_spectral_truncation(
    matrix: np.ndarray,
    *,
    matrix_id: str,
    k: int,
    target_vector: np.ndarray | None = None,
) -> SpectralTruncationAssessment:
    """Quantify operator-norm loss ||R - R_k||_2 = lambda_{k+1} and target quadratic loss (SHIELD-INV-009)."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise MatrixNumericalError("Spectral truncation requires a square symmetric matrix.")
    n = int(arr.shape[0])
    if not (1 <= k <= n):
        raise MatrixNumericalError(f"Retained rank k must satisfy 1 <= k <= {n}, got {k}.")
    sym = 0.5 * (arr + arr.T)
    vals, vecs = np.linalg.eigh(sym)
    order = np.argsort(vals)[::-1]
    vals = vals[order]
    vecs = vecs[:, order]

    total_trace = float(np.sum(np.maximum(vals, 0.0)))
    retained_trace = float(np.sum(np.maximum(vals[:k], 0.0)))
    trace_frac = (retained_trace / total_trace) if total_trace > 0 else 0.0
    op_loss = float(abs(vals[k])) if k < n else 0.0

    r_k = (vecs[:, :k] * vals[:k]) @ vecs[:, :k].T
    q_full: float | None = None
    q_ret: float | None = None
    q_rel_loss: float | None = None
    weyl_bound: float | None = None
    if target_vector is not None:
        x = np.asarray(target_vector, dtype=np.float64).reshape(-1)
        if x.shape[0] != n:
            raise MatrixNumericalError(f"target_vector length {x.shape[0]} != matrix dimension {n}.")
        q_full = float(x @ sym @ x)
        q_ret = float(x @ r_k @ x)
        weyl_bound = float(op_loss * float(x @ x))
        if abs(q_full) > 1e-15:
            q_rel_loss = float(abs(q_full - q_ret) / abs(q_full))

    return SpectralTruncationAssessment(
        matrix_id=matrix_id,
        full_dimension=n,
        retained_rank=k,
        retained_trace_fraction=trace_frac,
        operator_norm_loss=op_loss,
        target_quadratic_full=q_full,
        target_quadratic_retained=q_ret,
        target_relative_loss=q_rel_loss,
        weyl_quadratic_bound=weyl_bound,
    )
