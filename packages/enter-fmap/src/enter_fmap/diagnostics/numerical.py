"""Matrix representation reliability assessment (FMAP-INV-004, FMAP-INV-022, FMAP-B004, FMAP-B005)."""

from __future__ import annotations

import numpy as np

from enter_fmap.contracts.numerical import MatrixPropertyStatus, NumericalAssessment
from enter_fmap.exceptions import InvalidInputError
from enter_fmap.provenance.records import sha256_bytes


def assess_matrix_representation(
    matrix: np.ndarray,
    *,
    artifact_id: str | None = None,
    sym_tol: float = 1e-8,
    psd_tol: float = -1e-8,
    rank_tol: float = 1e-8,
    modified: bool = False,
    original_artifact_identity: str | None = None,
    transformation_witnesses: tuple[str, ...] = (),
) -> NumericalAssessment:
    """Inspect a square matrix without conflating singularity, inertia, and numerical rank."""
    arr = np.asarray(matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] == 0:
        raise InvalidInputError(f"Expected non-empty square 2D matrix, got shape {arr.shape!r}.")
    if not np.all(np.isfinite(arr)):
        return NumericalAssessment(
            status="failed",
            representation_status=MatrixPropertyStatus.FAILED,
            symmetry_status=MatrixPropertyStatus.FAILED,
            definiteness_status=MatrixPropertyStatus.FAILED,
            rank_status=MatrixPropertyStatus.FAILED,
            conditioning_status=MatrixPropertyStatus.FAILED,
            modification_status=MatrixPropertyStatus.MODIFIED if modified else MatrixPropertyStatus.UNMODIFIED,
            original_artifact_identity=original_artifact_identity or artifact_id,
            transformed_artifact_identity=artifact_id if modified else None,
            transformation_witnesses=transformation_witnesses,
            scientific_compatibility_status="unassessed",
            dimension=int(arr.shape[0]),
            limitations=("Matrix contains non-finite (NaN/Inf) entries.",),
        )

    digest = artifact_id or f"sha256:{sha256_bytes(arr.tobytes())[:16]}"
    max_asym = float(np.max(np.abs(arr - arr.T)))
    is_sym = max_asym <= sym_tol
    sym_arr = 0.5 * (arr + arr.T)
    eigvals = np.linalg.eigvalsh(sym_arr)
    min_eig = float(eigvals[0])
    max_eig = float(eigvals[-1])
    dim = int(arr.shape[0])

    # Explicit inertia (n_+, n_-, n_0) separated from full numerical rank (n_+ + n_-)
    n_positive = int(np.sum(eigvals > rank_tol))
    n_negative = int(np.sum(eigvals < -rank_tol))
    n_zero = dim - n_positive - n_negative
    full_rank = n_positive + n_negative

    is_psd = is_sym and (min_eig >= psd_tol)
    is_pd = is_sym and (min_eig > rank_tol)

    if is_pd:
        def_status = MatrixPropertyStatus.PASSED
        rank_status = MatrixPropertyStatus.PASSED
        cond = float(max_eig / min_eig)
        cond_status = MatrixPropertyStatus.PASSED if cond < 1e8 else MatrixPropertyStatus.FAILED
        rep_status = MatrixPropertyStatus.PASSED
        overall = "passed"
    elif is_psd:
        # Legitimate rank-deficient PSD matrix (e.g., perfect LD duplicates) is NOT corrupted (FMAP-B004).
        def_status = MatrixPropertyStatus.RANK_DEFICIENT_VALID
        rank_status = MatrixPropertyStatus.RANK_DEFICIENT_VALID
        cond = float("inf")
        cond_status = MatrixPropertyStatus.RANK_DEFICIENT_VALID
        rep_status = MatrixPropertyStatus.RANK_DEFICIENT_VALID
        overall = "passed_rank_deficient"
    else:
        def_status = MatrixPropertyStatus.FAILED
        if full_rank == 0:
            rank_status = MatrixPropertyStatus.FAILED
        elif full_rank == dim:
            rank_status = MatrixPropertyStatus.PASSED
        else:
            rank_status = MatrixPropertyStatus.RANK_DEFICIENT_VALID
        cond = None
        cond_status = MatrixPropertyStatus.FAILED
        rep_status = MatrixPropertyStatus.FAILED
        overall = "failed"

    lims: list[str] = [
        "Numerical representation validity does not establish population/reference compatibility (FMAP-INV-022)."
    ]
    if rep_status is MatrixPropertyStatus.RANK_DEFICIENT_VALID:
        lims.append("Matrix is positive semidefinite and rank-deficient; singularity alone is not corruption.")
    if n_negative > 0:
        lims.append(
            f"Matrix is indefinite with inertia (n_+={n_positive}, n_-={n_negative}, n_0={n_zero}); "
            f"full numerical rank={full_rank} is distinct from positive inertia n_+={n_positive}."
        )
    if modified:
        lims.append("Matrix was modified prior to assessment; scientific compatibility remains unassessed.")

    return NumericalAssessment(
        status=overall,
        representation_status=rep_status,
        symmetry_status=MatrixPropertyStatus.PASSED if is_sym else MatrixPropertyStatus.FAILED,
        definiteness_status=def_status,
        rank_status=rank_status,
        conditioning_status=cond_status,
        modification_status=MatrixPropertyStatus.MODIFIED if modified else MatrixPropertyStatus.UNMODIFIED,
        original_artifact_identity=original_artifact_identity or digest,
        transformed_artifact_identity=digest if modified else None,
        transformation_witnesses=transformation_witnesses,
        scientific_compatibility_status="unassessed",
        rank=full_rank,
        positive_rank=n_positive,
        n_positive=n_positive,
        n_negative=n_negative,
        n_zero=n_zero,
        dimension=dim,
        min_eigenvalue=round(min_eig, 12),
        condition_number=None if (cond is None or not np.isfinite(cond)) else round(cond, 6),
        limitations=tuple(lims),
    )
