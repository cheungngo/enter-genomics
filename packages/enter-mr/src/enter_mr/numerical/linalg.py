"""Audited numerical linear algebra and deterministic digest utilities."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import linalg as sp_linalg


def canonical_sha256(obj: Any) -> str:
    """Deterministic SHA-256 digest of JSON-serializable payloads or numpy arrays."""
    if isinstance(obj, np.ndarray):
        arr = np.ascontiguousarray(obj, dtype=np.float64)
        payload = arr.tobytes() + f"|shape={arr.shape}".encode("utf-8")
        return "sha256:" + hashlib.sha256(payload).hexdigest()
    encoded = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class EigenAudit:
    min_eigenvalue: float
    max_eigenvalue: float
    numerical_rank: int
    condition_number: float
    has_material_negative_eigenvalues: bool
    eigenvalues: tuple[float, ...]


def audit_symmetric_matrix(
    mat: np.ndarray,
    *,
    neg_tol: float = -1e-6,
    rank_tol: float = 1e-10,
) -> EigenAudit:
    """Audit symmetric matrix eigenvalues without silently clipping material negative eigenvalues (ENT308)."""
    arr = np.asarray(mat, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError(f"Expected square 2D matrix, got shape {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("Matrix contains non-finite values.")
    if not np.allclose(arr, arr.T, atol=1e-8):
        raise ValueError("Matrix is not symmetric within tolerance 1e-8.")
    sym = 0.5 * (arr + arr.T)
    eigvals = sp_linalg.eigvalsh(sym)
    min_eig = float(eigvals[0])
    max_eig = float(eigvals[-1])
    pos = eigvals[eigvals > rank_tol * max(1.0, abs(max_eig))]
    rank = int(pos.size)
    cond = float(max_eig / pos[0]) if pos.size > 0 and pos[0] > 0 else float("inf")
    return EigenAudit(
        min_eigenvalue=min_eig,
        max_eigenvalue=max_eig,
        numerical_rank=rank,
        condition_number=cond,
        has_material_negative_eigenvalues=bool(min_eig < neg_tol),
        eigenvalues=tuple(float(v) for v in eigvals),
    )


def audited_spd_solve(
    mat: np.ndarray,
    rhs: np.ndarray,
    *,
    neg_tol: float = -1e-6,
    cond_limit: float = 1e12,
) -> tuple[np.ndarray, EigenAudit]:
    """Solve mat @ x = rhs using audited factorization rather than raw matrix inversion (MR-402/MR-602)."""
    audit = audit_symmetric_matrix(mat, neg_tol=neg_tol)
    if audit.has_material_negative_eigenvalues:
        raise ValueError(
            f"Material negative eigenvalue detected ({audit.min_eigenvalue:.3e}); "
            "refusing to silently clip (ENT308)."
        )
    if audit.numerical_rank < mat.shape[0] or audit.condition_number > cond_limit:
        raise ValueError(
            f"Matrix is rank-deficient or ill-conditioned (rank={audit.numerical_rank}/{mat.shape[0]}, "
            f"cond={audit.condition_number:.3e})."
        )
    sym = 0.5 * (np.asarray(mat, dtype=np.float64) + np.asarray(mat, dtype=np.float64).T)
    sol = sp_linalg.solve(sym, np.asarray(rhs, dtype=np.float64), assume_a="pos")
    return sol, audit


def svd_rank_diagnostics(mat: np.ndarray, *, tol: float | None = None) -> dict[str, Any]:
    """Compute SVD rank, effective rank (entropy-based), condition number, and right singular vectors."""
    arr = np.asarray(mat, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D array, got shape {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("Design matrix contains non-finite values.")
    u, s, vt = sp_linalg.svd(arr, full_matrices=False)
    max_s = float(s[0]) if s.size > 0 else 0.0
    cutoff = tol if tol is not None else max(arr.shape) * np.finfo(np.float64).eps * max(1.0, max_s)
    num_rank = int(np.sum(s > cutoff))
    min_s = float(s[-1]) if s.size > 0 else 0.0
    cond = float(max_s / min_s) if min_s > cutoff else float("inf")
    if s.size > 0 and np.sum(s) > 0:
        p = s / np.sum(s)
        p_pos = p[p > 0]
        eff_rank = float(np.exp(-np.sum(p_pos * np.log(p_pos))))
    else:
        eff_rank = 0.0
    return {
        "u": u,
        "singular_values": s,
        "vt": vt,
        "numerical_rank": num_rank,
        "effective_rank": eff_rank,
        "smallest_singular_value": min_s,
        "largest_singular_value": max_s,
        "condition_number": cond,
        "cutoff": float(cutoff),
    }
