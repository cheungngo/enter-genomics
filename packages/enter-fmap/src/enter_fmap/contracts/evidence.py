"""Top-level EvidenceBundle contract separating all five evaluation dimensions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from enter_fmap.contracts.calibration import CalibrationAssessment
from enter_fmap.contracts.certification import ClaimCertificate, Decision, ExecutionStatus
from enter_fmap.contracts.governance import GovernanceDecision
from enter_fmap.contracts.identification import IdentificationAssessment
from enter_fmap.contracts.identity import EvidenceOrigin, MethodIdentity
from enter_fmap.contracts.missingness import MissingWitness
from enter_fmap.contracts.numerical import NumericalAssessment
from enter_fmap.contracts.provenance import ProvenanceRecord
from enter_fmap.exceptions import CertificationError, InvalidInputError, ScientificInvariantError
from enter_fmap.version import ENGINE_NAME, SCHEMA_VERSION, __version__


@dataclass(frozen=True)
class EvidenceBundle:
    """Self-describing, multi-axis statistical evidence bundle."""

    result_id: str
    method: MethodIdentity
    evidence_origin: EvidenceOrigin = EvidenceOrigin.ABSTRACT_FIXTURE
    schema_version: str = SCHEMA_VERSION
    engine: str = ENGINE_NAME
    engine_version: str = __version__
    execution_status: ExecutionStatus = ExecutionStatus.NOT_EXECUTED
    fallback_used: bool = False
    fallback_reason: str | None = None
    synthetic_substitution: bool = False
    numerical_assessment: NumericalAssessment = field(default_factory=NumericalAssessment)
    identification: IdentificationAssessment = field(default_factory=IdentificationAssessment)
    calibration: CalibrationAssessment = field(default_factory=CalibrationAssessment)
    certification_decision: Decision = Decision.INCONCLUSIVE
    certified_claims: tuple[ClaimCertificate, ...] = ()
    governance: GovernanceDecision = field(default_factory=GovernanceDecision)
    provenance: ProvenanceRecord = field(default_factory=ProvenanceRecord)
    missing_witnesses: tuple[MissingWitness, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.result_id, str) or not self.result_id.strip():
            raise InvalidInputError("EvidenceBundle.result_id must be a non-empty string.")
        if self.synthetic_substitution:
            raise ScientificInvariantError(
                "Standing invariant FMAP-INV-003 violated: silent synthetic substitution is prohibited."
            )
        if self.fallback_used and not (self.fallback_reason and self.fallback_reason.strip()):
            raise ScientificInvariantError(
                "Standing invariant FMAP-INV-014 violated: fallback_used=True requires an explicit fallback_reason."
            )
        if self.execution_status is ExecutionStatus.EXECUTION_FAILED and self.certification_decision is Decision.EXCLUDED:
            raise CertificationError(
                "A failed computation (EXECUTION_FAILED) must never be reported as scientific exclusion (EXCLUDED)."
            )
        if self.certification_decision is Decision.CERTIFIED and not self.certified_claims:
            raise CertificationError(
                "Bundle-level certification_decision='certified' requires at least one ClaimCertificate."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "engine": self.engine,
            "engine_version": self.engine_version,
            "result_id": self.result_id,
            "evidence_origin": self.evidence_origin.value,
            "method": self.method.to_dict(),
            "execution": {
                "status": self.execution_status.value,
                "fallback_used": self.fallback_used,
                "fallback_reason": self.fallback_reason,
                "synthetic_substitution": self.synthetic_substitution,
            },
            "numerical_assessment": self.numerical_assessment.to_dict(),
            "identification": self.identification.to_dict(),
            "calibration": self.calibration.to_dict(),
            "certification": {
                "decision": self.certification_decision.value,
                "certified_claims": [c.to_dict() for c in self.certified_claims],
            },
            "governance": self.governance.to_dict(),
            "provenance": self.provenance.to_dict(),
            "missing_witnesses": [m.to_dict() for m in self.missing_witnesses],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EvidenceBundle":
        if not isinstance(data, dict):
            raise InvalidInputError("EvidenceBundle payload must be a JSON object.")
        exec_block = data.get("execution", {})
        cert_block = data.get("certification", {})
        return cls(
            schema_version=str(data.get("schema_version", SCHEMA_VERSION)),
            engine=str(data.get("engine", ENGINE_NAME)),
            engine_version=str(data.get("engine_version", __version__)),
            result_id=str(data.get("result_id", "")),
            evidence_origin=EvidenceOrigin(data.get("evidence_origin", "unknown")),
            method=MethodIdentity.from_dict(data["method"]),
            execution_status=ExecutionStatus(exec_block.get("status", "not_executed")),
            fallback_used=bool(exec_block.get("fallback_used", False)),
            fallback_reason=exec_block.get("fallback_reason"),
            synthetic_substitution=bool(exec_block.get("synthetic_substitution", False)),
            numerical_assessment=NumericalAssessment.from_dict(data.get("numerical_assessment", {})),
            identification=IdentificationAssessment.from_dict(data.get("identification", {})),
            calibration=CalibrationAssessment.from_dict(data.get("calibration", {})),
            certification_decision=Decision(cert_block.get("decision", "inconclusive")),
            certified_claims=tuple(
                ClaimCertificate.from_dict(c) for c in cert_block.get("certified_claims", ())
            ),
            governance=GovernanceDecision.from_dict(data.get("governance", {})),
            provenance=ProvenanceRecord.from_dict(data.get("provenance", {})),
            missing_witnesses=tuple(
                MissingWitness.from_dict(m) for m in data.get("missing_witnesses", ())
            ),
        )
