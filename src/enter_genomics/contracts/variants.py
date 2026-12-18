"""ENTER-SIS 3.0 (SIS-303/304/305, EG-013/014/015) canonical variants, universes, and matrix certificates."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np


class MatrixCertificateError(ValueError):
    """Raised when a matrix certificate or orientation contract is violated."""


class MatrixKind(str, Enum):
    SIGNED_LD_R = "SIGNED_LD_R"
    SQUARED_LD_R2 = "SQUARED_LD_R2"
    COVARIANCE = "COVARIANCE"
    CORRELATION = "CORRELATION"
    LD_SCORE = "LD_SCORE"
    PREDICTION_WEIGHT = "PREDICTION_WEIGHT"
    SAMPLING_COVARIANCE = "SAMPLING_COVARIANCE"
    GENE_CORRELATION = "GENE_CORRELATION"


@dataclass(frozen=True)
class CanonicalVariant:
    genome_build: str
    chromosome: str
    position: int
    reference_allele: str
    alternate_allele: str
    rsid: str | None = None

    def __post_init__(self) -> None:
        if self.position <= 0:
            raise ValueError(f"Variant position must be positive, got {self.position}.")
        if not self.reference_allele or not self.alternate_allele:
            raise ValueError("Reference and alternate alleles must be non-empty.")

    @property
    def variant_id(self) -> str:
        return f"{self.genome_build}:{self.chromosome}:{self.position}:{self.reference_allele.upper()}:{self.alternate_allele.upper()}"

    @property
    def is_palindromic(self) -> bool:
        pair = {self.reference_allele.upper(), self.alternate_allele.upper()}
        return pair in ({"A", "T"}, {"C", "G"})

    def flipped(self) -> "CanonicalVariant":
        return CanonicalVariant(
            genome_build=self.genome_build,
            chromosome=self.chromosome,
            position=self.position,
            reference_allele=self.alternate_allele,
            alternate_allele=self.reference_allele,
            rsid=self.rsid,
        )


def _hash_strings(items: Sequence[str]) -> str:
    return hashlib.sha256("\n".join(items).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VariantUniverse:
    universe_id: str
    build: str
    ordered_variant_hash: str
    allele_hash: str
    source_dataset: str
    variant_count: int
    selection_history: tuple[str, ...] = ()
    exclusions: tuple[str, ...] = ()
    role: str = "generic"

    @classmethod
    def from_variants(
        cls,
        universe_id: str,
        variants: Sequence[CanonicalVariant],
        *,
        source_dataset: str,
        selection_history: Sequence[str] = (),
        exclusions: Sequence[str] = (),
        role: str = "generic",
    ) -> "VariantUniverse":
        if not variants:
            raise ValueError("VariantUniverse requires at least one CanonicalVariant.")
        builds = {v.genome_build for v in variants}
        if len(builds) != 1:
            raise ValueError(f"Mixed genome builds in VariantUniverse: {sorted(builds)}")
        build = next(iter(builds))
        pos_keys = [f"{v.genome_build}:{v.chromosome}:{v.position}" for v in variants]
        allele_keys = [v.variant_id for v in variants]
        return cls(
            universe_id=universe_id,
            build=build,
            ordered_variant_hash=_hash_strings(pos_keys),
            allele_hash=_hash_strings(allele_keys),
            source_dataset=source_dataset,
            variant_count=len(variants),
            selection_history=tuple(selection_history),
            exclusions=tuple(exclusions),
            role=role,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "universe_id": self.universe_id,
            "build": self.build,
            "ordered_variant_hash": self.ordered_variant_hash,
            "allele_hash": self.allele_hash,
            "source_dataset": self.source_dataset,
            "variant_count": self.variant_count,
            "selection_history": list(self.selection_history),
            "exclusions": list(self.exclusions),
            "role": self.role,
        }


def matrix_sha256(matrix: np.ndarray) -> str:
    arr = np.ascontiguousarray(np.asarray(matrix, dtype=np.float64))
    return hashlib.sha256(arr.tobytes()).hexdigest()


@dataclass(frozen=True)
class MatrixCertificate:
    matrix_id: str
    matrix_kind: MatrixKind
    shape: tuple[int, int]
    dtype: str
    matrix_sha256: str
    variant_hash: str
    allele_hash: str
    genome_build: str
    reference_population: str
    sample_size: int | None
    parent_certificate: str | None = None
    transformations: tuple[str, ...] = ()

    @classmethod
    def issue(
        cls,
        matrix: np.ndarray,
        *,
        matrix_id: str,
        matrix_kind: MatrixKind,
        universe: VariantUniverse,
        reference_population: str,
        sample_size: int | None = None,
        parent_certificate: str | None = None,
        transformations: Sequence[str] = (),
    ) -> "MatrixCertificate":
        arr = np.asarray(matrix, dtype=np.float64)
        if arr.ndim != 2:
            raise MatrixCertificateError(f"Expected 2D matrix, got shape {arr.shape}.")
        if matrix_kind == MatrixKind.SQUARED_LD_R2 and np.any(arr < -1e-12):
            raise MatrixCertificateError("SQUARED_LD_R2 matrix cannot contain negative entries.")
        return cls(
            matrix_id=matrix_id,
            matrix_kind=matrix_kind,
            shape=(int(arr.shape[0]), int(arr.shape[1])),
            dtype=str(arr.dtype),
            matrix_sha256=matrix_sha256(arr),
            variant_hash=universe.ordered_variant_hash,
            allele_hash=universe.allele_hash,
            genome_build=universe.build,
            reference_population=reference_population,
            sample_size=sample_size,
            parent_certificate=parent_certificate,
            transformations=tuple(transformations),
        )

    def verify(
        self,
        matrix: np.ndarray,
        universe: VariantUniverse,
        *,
        expected_kind: MatrixKind | None = None,
    ) -> None:
        arr = np.asarray(matrix, dtype=np.float64)
        if expected_kind is not None and self.matrix_kind != expected_kind:
            raise MatrixCertificateError(
                f"MatrixKind mismatch: expected {expected_kind.value}, got {self.matrix_kind.value}."
            )
        if tuple(arr.shape) != self.shape:
            raise MatrixCertificateError(f"Matrix shape mismatch: expected {self.shape}, got {arr.shape}.")
        if matrix_sha256(arr) != self.matrix_sha256:
            raise MatrixCertificateError("Matrix byte digest mismatch: certificate invalidated.")
        if universe.ordered_variant_hash != self.variant_hash:
            raise MatrixCertificateError("Variant order hash mismatch: orientation certificate invalidated.")
        if universe.allele_hash != self.allele_hash:
            raise MatrixCertificateError("Allele orientation hash mismatch: certificate invalidated.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "matrix_id": self.matrix_id,
            "matrix_kind": self.matrix_kind.value,
            "shape": list(self.shape),
            "dtype": self.dtype,
            "matrix_sha256": self.matrix_sha256,
            "variant_hash": self.variant_hash,
            "allele_hash": self.allele_hash,
            "genome_build": self.genome_build,
            "reference_population": self.reference_population,
            "sample_size": self.sample_size,
            "parent_certificate": self.parent_certificate,
            "transformations": list(self.transformations),
        }


def _verify_parent_transform_inputs(
    matrix: np.ndarray,
    effects: np.ndarray,
    variants: Sequence[CanonicalVariant],
    cert: MatrixCertificate,
    *,
    expected_kind: MatrixKind | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    arr = np.asarray(matrix, dtype=np.float64)
    eff = np.asarray(effects, dtype=np.float64)
    n = len(variants)
    if arr.ndim != 2 or arr.shape != (n, n):
        raise MatrixCertificateError(
            f"Matrix shape {arr.shape} does not match square variant count ({n}, {n})."
        )
    if eff.ndim != 1 or eff.shape[0] != n:
        raise MatrixCertificateError(
            f"Effects vector shape {eff.shape} does not match variant count ({n},)."
        )
    orig_u = VariantUniverse.from_variants(
        f"{cert.matrix_id}:parent_check",
        variants,
        source_dataset=cert.matrix_id,
    )
    cert.verify(arr, orig_u, expected_kind=expected_kind)
    return arr, eff


def reorient_alleles(
    matrix: np.ndarray,
    effects: np.ndarray,
    variants: Sequence[CanonicalVariant],
    flip_mask: Sequence[bool],
    cert: MatrixCertificate,
) -> tuple[np.ndarray, np.ndarray, tuple[CanonicalVariant, ...], MatrixCertificate]:
    """Co-transform signed LD R' = D R D and effects beta' = D beta with verified parent certificate."""
    arr, eff = _verify_parent_transform_inputs(
        matrix, effects, variants, cert, expected_kind=MatrixKind.SIGNED_LD_R
    )
    if len(flip_mask) != len(variants):
        raise MatrixCertificateError(
            f"flip_mask length ({len(flip_mask)}) does not match variant count ({len(variants)})."
        )
    signs = np.where(np.asarray(flip_mask, dtype=bool), -1.0, 1.0)
    d = np.diag(signs)
    r_prime = d @ arr @ d
    b_prime = signs * eff
    new_variants = tuple(v.flipped() if f else v for v, f in zip(variants, flip_mask))
    new_u = VariantUniverse.from_variants(
        f"{cert.matrix_id}:reoriented",
        new_variants,
        source_dataset=cert.matrix_id,
        selection_history=("allele_reorientation",),
    )
    new_cert = MatrixCertificate.issue(
        r_prime,
        matrix_id=f"{cert.matrix_id}:reoriented",
        matrix_kind=cert.matrix_kind,
        universe=new_u,
        reference_population=cert.reference_population,
        sample_size=cert.sample_size,
        parent_certificate=cert.matrix_sha256,
        transformations=cert.transformations + ("allele_reorientation:D*R*D",),
    )
    return r_prime, b_prime, new_variants, new_cert


def permute_ld_and_effects(
    matrix: np.ndarray,
    effects: np.ndarray,
    variants: Sequence[CanonicalVariant],
    perm: Sequence[int],
    cert: MatrixCertificate,
) -> tuple[np.ndarray, np.ndarray, tuple[CanonicalVariant, ...], MatrixCertificate]:
    """Co-transform R' = P R P^T and beta' = P beta for a verified complete bijection perm."""
    arr, eff = _verify_parent_transform_inputs(matrix, effects, variants, cert)
    n = len(variants)
    perm_list = [int(i) for i in perm]
    if len(perm_list) != n or set(perm_list) != set(range(n)):
        raise MatrixCertificateError(
            f"perm must be a complete bijection of 0..{n - 1} (no duplicates, omissions, or out-of-range indices); "
            f"got {perm_list!r}. Use subset_ld_and_effects for subset selection."
        )
    idx = np.asarray(perm_list, dtype=int)
    r_prime = arr[np.ix_(idx, idx)]
    b_prime = eff[idx]
    new_variants = tuple(variants[i] for i in perm_list)
    new_u = VariantUniverse.from_variants(
        f"{cert.matrix_id}:permuted",
        new_variants,
        source_dataset=cert.matrix_id,
        selection_history=("variant_permutation",),
    )
    new_cert = MatrixCertificate.issue(
        r_prime,
        matrix_id=f"{cert.matrix_id}:permuted",
        matrix_kind=cert.matrix_kind,
        universe=new_u,
        reference_population=cert.reference_population,
        sample_size=cert.sample_size,
        parent_certificate=cert.matrix_sha256,
        transformations=cert.transformations + ("permutation:P*R*P.T",),
    )
    return r_prime, b_prime, new_variants, new_cert


def subset_ld_and_effects(
    matrix: np.ndarray,
    effects: np.ndarray,
    variants: Sequence[CanonicalVariant],
    indices: Sequence[int],
    cert: MatrixCertificate,
    *,
    reason: str = "variant_subset_selection",
) -> tuple[np.ndarray, np.ndarray, tuple[CanonicalVariant, ...], MatrixCertificate]:
    """Explicit subset selection (distinct from bijection permutation) with parent certificate verification."""
    arr, eff = _verify_parent_transform_inputs(matrix, effects, variants, cert)
    n = len(variants)
    idx_list = [int(i) for i in indices]
    if not idx_list:
        raise MatrixCertificateError("Subset selection requires at least one variant index.")
    if any(i < 0 or i >= n for i in idx_list):
        raise MatrixCertificateError(f"Subset indices out of range 0..{n - 1}: {idx_list!r}")
    if len(set(idx_list)) != len(idx_list):
        raise MatrixCertificateError(f"Subset selection cannot contain duplicate indices: {idx_list!r}")

    idx = np.asarray(idx_list, dtype=int)
    r_sub = arr[np.ix_(idx, idx)]
    b_sub = eff[idx]
    new_variants = tuple(variants[i] for i in idx_list)
    excluded = tuple(variants[i].variant_id for i in range(n) if i not in set(idx_list))
    new_u = VariantUniverse.from_variants(
        f"{cert.matrix_id}:subset",
        new_variants,
        source_dataset=cert.matrix_id,
        selection_history=(reason,),
        exclusions=excluded,
    )
    new_cert = MatrixCertificate.issue(
        r_sub,
        matrix_id=f"{cert.matrix_id}:subset",
        matrix_kind=cert.matrix_kind,
        universe=new_u,
        reference_population=cert.reference_population,
        sample_size=cert.sample_size,
        parent_certificate=cert.matrix_sha256,
        transformations=cert.transformations + (f"subset_selection:{reason}",),
    )
    return r_sub, b_sub, new_variants, new_cert
