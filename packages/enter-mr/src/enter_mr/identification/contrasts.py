"""MR-302: Identifiable contrasts and exposure equivalence classes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from enter_mr.numerical.linalg import svd_rank_diagnostics


@dataclass(frozen=True)
class IdentifiableContrast:
    label: str
    contrast_vector: tuple[float, ...]
    estimable: bool
    nullspace_projection_norm: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "contrast_vector": list(self.contrast_vector),
            "estimable": self.estimable,
            "nullspace_projection_norm": self.nullspace_projection_norm,
        }


@dataclass(frozen=True)
class ExposureEquivalenceClass:
    members: tuple[str, ...]
    representative_direction: tuple[float, ...]
    individually_identifiable: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "members": list(self.members),
            "representative_direction": list(self.representative_direction),
            "individually_identifiable": self.individually_identifiable,
        }


@dataclass(frozen=True)
class WeakDirectionReport:
    direction: tuple[float, ...]
    singular_value: float
    relative_strength: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "direction": list(self.direction),
            "singular_value": self.singular_value,
            "relative_strength": self.relative_strength,
        }


@dataclass(frozen=True)
class ContrastIdentificationCertificate:
    n_exposures: int
    numerical_rank: int
    contrasts: tuple[IdentifiableContrast, ...]
    weak_directions: tuple[WeakDirectionReport, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_exposures": self.n_exposures,
            "numerical_rank": self.numerical_rank,
            "contrasts": [c.to_dict() for c in self.contrasts],
            "weak_directions": [w.to_dict() for w in self.weak_directions],
        }


def check_contrast_identifiability(
    G: np.ndarray,
    contrasts: dict[str, np.ndarray],
    *,
    orthogonality_tol: float = 1e-8,
) -> ContrastIdentificationCertificate:
    """Check whether c^T theta lies in the row space of G (c orthogonal to Null(G), MR-302)."""
    G_mat = np.asarray(G, dtype=np.float64)
    if G_mat.ndim != 2:
        raise ValueError("G must be 2D (p, K).")
    _, k = G_mat.shape
    svd = svd_rank_diagnostics(G_mat)
    rank = svd["numerical_rank"]
    s = svd["singular_values"]
    vt = svd["vt"]
    max_s = svd["largest_singular_value"]

    # Nullspace basis rows of vt beyond rank
    null_basis = vt[rank:, :] if rank < vt.shape[0] else np.zeros((0, k), dtype=np.float64)

    evaluated: list[IdentifiableContrast] = []
    for label, c_raw in contrasts.items():
        c = np.asarray(c_raw, dtype=np.float64)
        if c.shape != (k,):
            raise ValueError(f"Contrast {label!r} has shape {c.shape}, expected ({k},).")
        c_norm = float(np.linalg.norm(c))
        if c_norm == 0.0:
            raise ValueError(f"Contrast {label!r} cannot be the zero vector.")
        if null_basis.shape[0] == 0:
            proj_norm = 0.0
        else:
            proj = null_basis.T @ (null_basis @ c)
            proj_norm = float(np.linalg.norm(proj) / c_norm)
        evaluated.append(
            IdentifiableContrast(
                label=label,
                contrast_vector=tuple(float(v) for v in c),
                estimable=bool(proj_norm <= orthogonality_tol),
                nullspace_projection_norm=proj_norm,
            )
        )

    weak_reports: list[WeakDirectionReport] = []
    for idx_s, sv in enumerate(s):
        rel = float(sv / max_s) if max_s > 0 else 0.0
        if idx_s >= rank or rel < 1e-2:
            weak_reports.append(
                WeakDirectionReport(
                    direction=tuple(float(v) for v in vt[idx_s]),
                    singular_value=float(sv),
                    relative_strength=rel,
                )
            )

    return ContrastIdentificationCertificate(
        n_exposures=k,
        numerical_rank=rank,
        contrasts=tuple(evaluated),
        weak_directions=tuple(weak_reports),
    )
