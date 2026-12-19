"""Method Execution Certificates (ENTER-SIS 4.0 / P0 Execution Truth).

Enforces five standing distinctions:
1. Package availability is not execution.
2. Execution is not numerical parity.
3. Numerical parity is not empirical validation.
4. Empirical validation is not biological identification.
5. Biological identification is not clinical evidence.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.version import BAR_INCREMENT


class ImplementationKind(str, Enum):
    REFERENCE_PACKAGE = "REFERENCE_PACKAGE"
    VALIDATED_EQUIVALENT = "VALIDATED_EQUIVALENT"
    CUSTOM_APPROXIMATION = "CUSTOM_APPROXIMATION"
    FALLBACK_STUB = "FALLBACK_STUB"


class ReferenceParityStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    NOT_EVALUATED = "NOT_EVALUATED"


class ConvergenceStatus(str, Enum):
    CONVERGED = "CONVERGED"
    NOT_CONVERGED = "NOT_CONVERGED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    UNKNOWN = "UNKNOWN"


def _canonical_digest(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class MethodExecutionCertificate:
    """Mandatory execution-truth certificate attached to empirical statistical results."""

    requested_method: str
    executed_method: str
    implementation_kind: ImplementationKind
    implementation_version: str
    reference_method: str
    reference_parity: ReferenceParityStatus
    fallback_used: bool
    fallback_reason: str | None
    input_digest: str
    parameter_digest: str
    code_digest: str
    convergence_status: ConvergenceStatus
    claim_ceiling: str
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ScientificInvariantError("METHOD_EXECUTION_VIOLATION", "BAR_INCREMENT must remain strictly 0 in MethodExecutionCertificate.")
        if not self.requested_method or not self.executed_method:
            raise ScientificInvariantError("METHOD_EXECUTION_VIOLATION", "requested_method and executed_method must be non-empty.")
        if self.fallback_used and not self.fallback_reason:
            raise ScientificInvariantError("METHOD_EXECUTION_VIOLATION", "fallback_reason is mandatory whenever fallback_used=True.")
        # Package availability is not execution: custom approximations cannot claim reference parity as VERIFIED
        # without explicit reference evaluation, and must cap claim_ceiling at EXPLORATORY_ONLY when unverified.
        if (
            self.implementation_kind in (ImplementationKind.CUSTOM_APPROXIMATION, ImplementationKind.FALLBACK_STUB)
            and self.reference_parity != ReferenceParityStatus.VERIFIED
            and self.claim_ceiling not in ("EXPLORATORY_ONLY", "NO_SCIENTIFIC_CLAIM_UNIDENTIFIED", "ASSOCIATION_ONLY")
        ):
            raise ScientificInvariantError("METHOD_EXECUTION_VIOLATION", 
                f"Unverified {self.implementation_kind.value} '{self.executed_method}' cannot carry claim_ceiling='{self.claim_ceiling}'."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "requested_method": self.requested_method,
            "executed_method": self.executed_method,
            "implementation_kind": self.implementation_kind.value,
            "implementation_version": self.implementation_version,
            "reference_method": self.reference_method,
            "reference_parity": self.reference_parity.value,
            "fallback_used": self.fallback_used,
            "fallback_reason": self.fallback_reason,
            "input_digest": self.input_digest,
            "parameter_digest": self.parameter_digest,
            "code_digest": self.code_digest,
            "convergence_status": self.convergence_status.value,
            "claim_ceiling": self.claim_ceiling,
            "bar_increment": self.bar_increment,
        }


def issue_execution_certificate(
    *,
    requested_method: str,
    executed_method: str,
    implementation_kind: ImplementationKind,
    implementation_version: str,
    reference_method: str,
    inputs: Mapping[str, Any],
    parameters: Mapping[str, Any],
    code_identity: str,
    reference_parity: ReferenceParityStatus = ReferenceParityStatus.NOT_EVALUATED,
    fallback_used: bool = False,
    fallback_reason: str | None = None,
    convergence_status: ConvergenceStatus = ConvergenceStatus.UNKNOWN,
    claim_ceiling: str | None = None,
) -> MethodExecutionCertificate:
    """Create a deterministic, digest-backed MethodExecutionCertificate."""
    if claim_ceiling is None:
        if (
            implementation_kind in (ImplementationKind.CUSTOM_APPROXIMATION, ImplementationKind.FALLBACK_STUB)
            and reference_parity != ReferenceParityStatus.VERIFIED
        ):
            claim_ceiling = "EXPLORATORY_ONLY"
        else:
            claim_ceiling = "MODEL_CONDITIONAL"

    return MethodExecutionCertificate(
        requested_method=requested_method,
        executed_method=executed_method,
        implementation_kind=implementation_kind,
        implementation_version=implementation_version,
        reference_method=reference_method,
        reference_parity=reference_parity,
        fallback_used=fallback_used,
        fallback_reason=fallback_reason,
        input_digest=_canonical_digest(inputs),
        parameter_digest=_canonical_digest(parameters),
        code_digest=_canonical_digest({"code_identity": code_identity, "version": implementation_version}),
        convergence_status=convergence_status,
        claim_ceiling=claim_ceiling,
        bar_increment=BAR_INCREMENT,
    )


def require_truthful_method_identity(
    cert: MethodExecutionCertificate,
    *,
    claimed_backend_label: str,
) -> None:
    """Reject backend labels that masquerade as a reference package when a custom approximation ran."""
    if (
        cert.implementation_kind in (ImplementationKind.CUSTOM_APPROXIMATION, ImplementationKind.FALLBACK_STUB)
        and claimed_backend_label.strip().lower() == cert.reference_method.strip().lower()
    ):
        raise ScientificInvariantError("METHOD_EXECUTION_VIOLATION", 
            f"Backend label '{claimed_backend_label}' cannot claim reference method '{cert.reference_method}' "
            f"when executed_method is '{cert.executed_method}' ({cert.implementation_kind.value})."
        )
