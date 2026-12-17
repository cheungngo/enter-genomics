"""ENTER-FMAP stable public API.

Experimental research programs (FMAP-R1..FMAP-R4) live exclusively under
enter_fmap.experimental and are intentionally NOT re-exported here.
"""

from enter_fmap.certification.verification import verify_bundle, verify_claim_certificate
from enter_fmap.contracts import (
    CalibrationAssessment,
    CalibrationStatus,
    CertificationClass,
    ClaimCertificate,
    Decision,
    EquivalenceKind,
    EquivalenceWitness,
    EvidenceBundle,
    EvidenceOrigin,
    ExecutionStatus,
    ExecutionWitness,
    GateOutcome,
    GovernanceDecision,
    IdentificationAssessment,
    IdentificationStatus,
    MatrixPropertyStatus,
    MethodIdentity,
    MethodStatus,
    MissingnessState,
    MissingWitness,
    NumericalAssessment,
    ProvenanceRecord,
    VerificationReport,
)
from enter_fmap.diagnostics.numerical import assess_matrix_representation
from enter_fmap.governance.invariants import verify_all_gates
from enter_fmap.identification.equivalence import (
    assess_approximate_similarity,
    assess_target_identification,
    partition_exact_equivalence,
)
from enter_fmap.provenance.records import count_independent_evidence, sha256_bytes, sha256_json
from enter_fmap.version import BAR_INCREMENT, ENGINE_NAME, ENTER_SIS_TARGET, SCHEMA_VERSION, __version__

__all__ = [
    "BAR_INCREMENT",
    "CalibrationAssessment",
    "CalibrationStatus",
    "CertificationClass",
    "ClaimCertificate",
    "Decision",
    "ENGINE_NAME",
    "ENTER_SIS_TARGET",
    "EquivalenceKind",
    "EquivalenceWitness",
    "EvidenceBundle",
    "EvidenceOrigin",
    "ExecutionStatus",
    "ExecutionWitness",
    "GateOutcome",
    "GovernanceDecision",
    "IdentificationAssessment",
    "IdentificationStatus",
    "MatrixPropertyStatus",
    "MethodIdentity",
    "MethodStatus",
    "MissingWitness",
    "MissingnessState",
    "NumericalAssessment",
    "ProvenanceRecord",
    "SCHEMA_VERSION",
    "VerificationReport",
    "__version__",
    "assess_approximate_similarity",
    "assess_matrix_representation",
    "assess_target_identification",
    "count_independent_evidence",
    "partition_exact_equivalence",
    "sha256_bytes",
    "sha256_json",
    "verify_all_gates",
    "verify_bundle",
    "verify_claim_certificate",
]
