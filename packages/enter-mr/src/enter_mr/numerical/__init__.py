"""Audited numerical primitives for enter-mr."""

from enter_mr.numerical.linalg import (
    EigenAudit,
    audit_symmetric_matrix,
    audited_spd_solve,
    canonical_sha256,
    svd_rank_diagnostics,
)

__all__ = [
    "EigenAudit",
    "audit_symmetric_matrix",
    "audited_spd_solve",
    "canonical_sha256",
    "svd_rank_diagnostics",
]
