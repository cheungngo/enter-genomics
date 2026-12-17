"""Explicit runtime exceptions for ENTER-FMAP scientific guards.

All mandatory scientific invariants raise explicit exceptions here rather than
relying on Python assert statements, ensuring enforcement persists under python -O
(FMAP-INV-020).
"""

from __future__ import annotations


class EnterFmapError(Exception):
    """Base exception for ENTER-FMAP."""

    exit_code: int = 1


class InvalidInputError(EnterFmapError):
    """Raised on malformed input representations."""

    exit_code: int = 10


class MissingEvidenceError(EnterFmapError):
    """Raised when mandatory evidence is missing."""

    exit_code: int = 11


class UnsupportedCapabilityError(EnterFmapError):
    """Raised when an unimplemented or unsupported capability is invoked."""

    exit_code: int = 12


class UnsupportedMethodIdentityError(EnterFmapError):
    """Raised when a method identity is missing, inconsistent, or falsely attributed."""

    exit_code: int = 13


class VerificationFailureError(EnterFmapError):
    """Raised when artifact or certificate verification fails."""

    exit_code: int = 20


class ProvenanceError(EnterFmapError):
    """Raised when provenance metadata is absent, malformed, or inconsistent."""

    exit_code: int = 21


class ScientificInvariantError(EnterFmapError):
    """Raised when a standing scientific invariant (FMAP-INV-*) is violated."""

    exit_code: int = 22


class MissingnessViolationError(ScientificInvariantError):
    """Raised when missingness is coerced to zero or mixed with observed values (FMAP-INV-002)."""

    exit_code: int = 22


class EquivalenceContractError(ScientificInvariantError):
    """Raised when approximate similarity is silently collapsed into exact equivalence (FMAP-INV-012)."""

    exit_code: int = 22


class CertificationError(ScientificInvariantError):
    """Raised when an unqualified or unsupported claim certificate is constructed (FMAP-INV-015)."""

    exit_code: int = 22


class ExperimentalPromotionError(EnterFmapError):
    """Raised when an experimental method attempts automatic promotion (FMAP-INV-018)."""

    exit_code: int = 23


class NumericalContractError(EnterFmapError):
    """Raised when numerical representation contracts or modification witnesses fail (FMAP-INV-004)."""

    exit_code: int = 30
