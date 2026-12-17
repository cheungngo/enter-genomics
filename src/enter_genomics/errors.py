"""Centralized exception hierarchy and CLI exit-code contract for ENTER-Genomics."""

from __future__ import annotations

from typing import Any

# Standard CLI exit-code contract (BUG-011 / Section 9)
EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_INVALID_ARGS = 2
EXIT_INVALID_MANIFEST = 3
EXIT_MISSING_CAPABILITY = 4
EXIT_VERIFICATION_FAILURE = 5
EXIT_GOVERNANCE_REFUSAL = 6
EXIT_INCOMPLETE_EXECUTION = 7
EXIT_INCOMPATIBLE_VERSION = 8
EXIT_GATE_FAILURE = 9


class EnterGenomicsError(Exception):
    """Base exception for all ENTER-Genomics platform errors."""

    default_code = "EG_PLATFORM_000"
    default_category = "platform"
    default_exit_code = EXIT_FAILURE

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        category: str | None = None,
        stage: str = "runtime",
        recoverable: bool = False,
        exit_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or self.default_code
        self.category = category or self.default_category
        self.stage = stage
        self.recoverable = recoverable
        self.exit_code = self.default_exit_code if exit_code is None else exit_code
        self.details = details or {}

    def to_envelope(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "error": {
                "code": self.code,
                "category": self.category,
                "message": self.message,
                "recoverable": self.recoverable,
                "stage": self.stage,
            }
        }
        if self.details:
            payload["error"]["details"] = self.details
        return payload


class ConfigurationError(EnterGenomicsError):
    default_code = "EG_CONFIG_001"
    default_category = "configuration"
    default_exit_code = EXIT_INVALID_MANIFEST


class ManifestParseError(ConfigurationError):
    default_code = "EG_MANIFEST_PARSE_001"


class ManifestValidationError(ConfigurationError, ValueError):
    default_code = "EG_MANIFEST_001"


class UnsupportedConfigurationError(ConfigurationError):
    default_code = "EG_CONFIG_UNSUPPORTED_001"


class CapabilityError(EnterGenomicsError):
    default_code = "EG_CAPABILITY_001"
    default_category = "capability"
    default_exit_code = EXIT_MISSING_CAPABILITY


class MissingDependencyError(CapabilityError):
    default_code = "EG_CAPABILITY_MISSING_001"


class IncompatibleVersionError(CapabilityError):
    default_code = "EG_CAPABILITY_VERSION_001"
    default_exit_code = EXIT_INCOMPATIBLE_VERSION


class WorkflowError(EnterGenomicsError):
    default_code = "EG_WORKFLOW_001"
    default_category = "workflow"
    default_exit_code = EXIT_INCOMPLETE_EXECUTION


class InvalidTaskStateError(WorkflowError):
    default_code = "EG_WORKFLOW_STATE_001"


class DependencyFailureError(WorkflowError):
    default_code = "EG_WORKFLOW_DEP_001"


class ExecutionRefusedError(WorkflowError):
    default_code = "EG_WORKFLOW_REFUSED_001"
    default_exit_code = EXIT_GOVERNANCE_REFUSAL


class ProvenanceError(EnterGenomicsError):
    default_code = "EG_PROVENANCE_001"
    default_category = "provenance"
    default_exit_code = EXIT_VERIFICATION_FAILURE


class VerificationError(EnterGenomicsError):
    default_code = "EG_VERIFICATION_001"
    default_category = "verification"
    default_exit_code = EXIT_VERIFICATION_FAILURE


class BundleIntegrityError(VerificationError):
    default_code = "EG_VERIFICATION_BUNDLE_001"


class SchemaMismatchError(VerificationError):
    default_code = "EG_VERIFICATION_SCHEMA_001"
    default_exit_code = EXIT_INCOMPATIBLE_VERSION


class ReplayMismatchError(VerificationError):
    default_code = "EG_VERIFICATION_REPLAY_001"


class GovernanceError(EnterGenomicsError):
    default_code = "EG_GOVERNANCE_001"
    default_category = "governance"
    default_exit_code = EXIT_GOVERNANCE_REFUSAL


class ReportingError(EnterGenomicsError):
    default_code = "EG_REPORTING_001"
    default_category = "reporting"
    default_exit_code = EXIT_FAILURE
