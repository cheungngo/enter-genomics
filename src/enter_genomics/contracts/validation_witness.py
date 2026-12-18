"""Validation and method-identity execution witnesses (ENTER-SIS 3.1 / PLAN-009 / PLAN-010).

Permanent invariants:
- Observing a numerical result does NOT establish ValidationState.REFERENCE_COMPARED.
- REFERENCE_COMPARED requires a passing ValidationWitness with explicit tolerances.
- Local approximations cannot inherit the engine identity or validation status of an imported package.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.results import ValidationState


def _canonical_digest(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class ValidationWitness:
    """Mandatory witness required before any result may claim ValidationState.REFERENCE_COMPARED."""

    reference_implementation: str
    reference_version: str
    input_fixture_digest: str
    expected_outputs: dict[str, float]
    observed_outputs: dict[str, float]
    abs_tol: float
    rel_tol: float
    passed: bool
    validated_parameter_range: str

    def __post_init__(self) -> None:
        if not self.reference_implementation.strip() or not self.reference_version.strip():
            raise ScientificInvariantError("VAL-001", "ValidationWitness requires reference_implementation and reference_version.")
        if not self.input_fixture_digest.strip():
            raise ScientificInvariantError("VAL-002", "ValidationWitness requires a non-empty input_fixture_digest.")
        if self.abs_tol < 0 or self.rel_tol < 0:
            raise ScientificInvariantError("VAL-003", "ValidationWitness tolerances must be non-negative.")

    def verify_tolerances(self) -> bool:
        if not self.expected_outputs:
            return False
        for k, exp in self.expected_outputs.items():
            if k not in self.observed_outputs:
                return False
            obs = self.observed_outputs[k]
            if abs(obs - exp) > (self.abs_tol + self.rel_tol * abs(exp)):
                return False
        return bool(self.passed)

    def to_dict(self) -> dict[str, Any]:
        return {
            "reference_implementation": self.reference_implementation,
            "reference_version": self.reference_version,
            "input_fixture_digest": self.input_fixture_digest,
            "expected_outputs": dict(self.expected_outputs),
            "observed_outputs": dict(self.observed_outputs),
            "abs_tol": self.abs_tol,
            "rel_tol": self.rel_tol,
            "passed": self.passed,
            "validated_parameter_range": self.validated_parameter_range,
        }


def resolve_validation_state(
    *,
    observed: bool,
    validation_witness: ValidationWitness | None = None,
) -> ValidationState:
    """Assign REFERENCE_COMPARED only when a passing ValidationWitness verifies tolerances."""
    if not observed:
        return ValidationState.NOT_VALIDATED
    if validation_witness is not None and validation_witness.verify_tolerances():
        return ValidationState.REFERENCE_COMPARED
    return ValidationState.COMPUTED_UNVALIDATED


@dataclass(frozen=True)
class MethodExecutionWitness:
    """Mandatory execution witness enforcing method identity and fallback transparency (PLAN-010)."""

    requested_engine: str
    requested_method: str
    executed_engine: str
    executed_method: str
    implementation_kind: str
    package_version: str
    source_commit: str
    fallback_used: bool
    input_digest: str
    parameter_digest: str
    execution_status: str = "COMPLETED"
    validation_status: str = "COMPUTED_UNVALIDATED"
    fallback_reason: str | None = None
    estimand_changed: bool = False
    validated_against_requested: bool = False
    eligible_for_evidence_integration: bool = True

    def __post_init__(self) -> None:
        if self.fallback_used and not (self.fallback_reason and self.fallback_reason.strip()):
            raise ScientificInvariantError(
                "PLAN-010",
                "MethodExecutionWitness with fallback_used=True requires a non-empty fallback_reason.",
            )
        if self.fallback_used and not self.validated_against_requested and self.validation_status == "REFERENCE_COMPARED":
            raise ScientificInvariantError(
                "PLAN-010",
                "An unvalidated fallback cannot inherit REFERENCE_COMPARED validation status.",
            )
        if self.executed_engine != self.requested_engine and not self.fallback_used:
            raise ScientificInvariantError(
                "PLAN-010",
                f"executed_engine ({self.executed_engine}) != requested_engine ({self.requested_engine}) "
                "must set fallback_used=True with an explicit fallback_reason.",
            )

    @classmethod
    def build(
        cls,
        *,
        requested_engine: str,
        requested_method: str,
        executed_engine: str,
        executed_method: str,
        implementation_kind: str,
        package_version: str,
        source_commit: str,
        inputs: Any,
        parameters: Any,
        fallback_used: bool = False,
        fallback_reason: str | None = None,
        estimand_changed: bool = False,
        validated_against_requested: bool = False,
        validation_status: str = "COMPUTED_UNVALIDATED",
    ) -> "MethodExecutionWitness":
        eligible = not (fallback_used and (estimand_changed or not validated_against_requested))
        return cls(
            requested_engine=requested_engine,
            requested_method=requested_method,
            executed_engine=executed_engine,
            executed_method=executed_method,
            implementation_kind=implementation_kind,
            package_version=package_version,
            source_commit=source_commit,
            fallback_used=fallback_used,
            input_digest=_canonical_digest(inputs),
            parameter_digest=_canonical_digest(parameters),
            execution_status="COMPLETED",
            validation_status=validation_status,
            fallback_reason=fallback_reason,
            estimand_changed=estimand_changed,
            validated_against_requested=validated_against_requested,
            eligible_for_evidence_integration=eligible,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "requested_engine": self.requested_engine,
            "requested_method": self.requested_method,
            "executed_engine": self.executed_engine,
            "executed_method": self.executed_method,
            "implementation_kind": self.implementation_kind,
            "package_version": self.package_version,
            "source_commit": self.source_commit,
            "fallback_used": self.fallback_used,
            "fallback_reason": self.fallback_reason,
            "estimand_changed": self.estimand_changed,
            "validated_against_requested": self.validated_against_requested,
            "eligible_for_evidence_integration": self.eligible_for_evidence_integration,
            "input_digest": self.input_digest,
            "parameter_digest": self.parameter_digest,
            "execution_status": self.execution_status,
            "validation_status": self.validation_status,
        }
