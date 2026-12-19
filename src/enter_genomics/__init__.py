"""ENTER-Genomics: Unified computational genomics and scientific evidence-governance platform (ENTER-SIS 4.0)."""

from enter_genomics.algorithms.cross_ancestry import (
    CanonicalOrderedVariant,
    align_signed_ld_matrix,
    correlated_composite_stouffer,
    deterministic_shared_variants,
    shared_single_signal_marginal_abf,
)
from enter_genomics.algorithms.molecular_resolution import (
    MolecularDistinguishabilityAudit,
    MolecularResolutionSet,
    MolecularResolutionState,
    audit_molecular_distinguishability,
    resolve_competing_coloc_candidates,
)
from enter_genomics.api import (
    CapabilityUnavailableError,
    Study,
    StudyResult,
    cgr,
    coloc,
    core,
    ldsc,
    magma,
    mr,
    twas,
)
from enter_genomics.atlas.observation_certificate import (
    AncestryTransferCertificate,
    ObservationCertificate,
    RepresentationSensitivityClass,
    TemporalDesignKind,
)
from enter_genomics.capabilities import discover_capabilities
from enter_genomics.companion import (
    ConnectionEdge,
    ConnectionEdgeKind,
    GroundedEvidenceRecord,
    ScientificCompanionV2,
    ScientificProblem,
    build_study_083_companion,
)
from enter_genomics.contracts import (
    CanonicalVariant,
    Lifted,
    MatrixCertificate,
    MatrixKind,
    MissingReason,
    MissingWitness,
    ScientificResultV3,
    VariantUniverse,
)
from enter_genomics.contracts.guards import ScientificInvariantError, require_bar_increment_zero, require_complete_panel, require_disjoint
from enter_genomics.contracts.handoff import BiologicalAxis, CrossStudyHandoff
from enter_genomics.contracts.lineage import DatasetLineage, OverlapClassification, ReplicationAccounting, account_independent_replications
from enter_genomics.contracts.method_execution import (
    ConvergenceStatus,
    ImplementationKind,
    MethodExecutionCertificate,
    ReferenceParityStatus,
    issue_execution_certificate,
    require_truthful_method_identity,
)
from enter_genomics.contracts.missingness import MissingDataPolicy
from enter_genomics.contracts.molecular import MarginalQTL, MolecularPredictionWeight, require_marginal_qtl_for_mr_or_coloc
from enter_genomics.contracts.phenotypes import (
    AlleleFrequencyRecord,
    PhenotypeCompatibility,
    PhenotypeCompatibilityContract,
    require_comparable_for_meta_analysis,
)
from enter_genomics.contracts.validation_witness import MethodExecutionWitness, ValidationWitness, resolve_validation_state
from enter_genomics.data.acquisition import (
    AcquisitionFailureCode,
    AcquisitionRecord,
    AcquisitionState,
    compute_content_cache_key,
    detect_html_masquerade,
    resolve_geo_supplementary_files,
    verify_downloaded_artifact,
)
from enter_genomics.discriminate.planner import (
    CandidateFollowUpAction,
    evidence_saturation_audit,
    information_loss_audit,
    rank_next_evidence_actions,
)
from enter_genomics.evidence.independence import (
    DatasetNode,
    DependenceEdge,
    DependenceRelation,
    EvidenceIndependenceGraph,
)
from enter_genomics.evidence.ledgers import LedgerStatus, SevenLedgerSuite, evaluate_ledger_status
from enter_genomics.governance.artifact_audit import GateArtifactVerification, verify_gate_evidence_artifact
from enter_genomics.governance.claim_compiler import (
    ClaimCompilationResult,
    ClaimLevel,
    ClaimStatus,
    audit_handoff_payload,
    compile_claim,
)
from enter_genomics.governance.hypothesis_policy import HypothesisPolicy, LogicalOperator, evaluate_compound_claim
from enter_genomics.governance.policy import PromotionDecision, PromotionPolicy
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__

__all__ = [
    "AcquisitionFailureCode",
    "AcquisitionRecord",
    "AcquisitionState",
    "AlleleFrequencyRecord",
    "AncestryTransferCertificate",
    "BAR_INCREMENT",
    "BiologicalAxis",
    "CandidateFollowUpAction",
    "CanonicalOrderedVariant",
    "CanonicalVariant",
    "CapabilityUnavailableError",
    "ClaimCompilationResult",
    "ClaimLevel",
    "ClaimStatus",
    "ConnectionEdge",
    "ConnectionEdgeKind",
    "ConvergenceStatus",
    "CrossStudyHandoff",
    "DatasetLineage",
    "DatasetNode",
    "DependenceEdge",
    "DependenceRelation",
    "ENTER_SIS_VERSION",
    "EvidenceIndependenceGraph",
    "GateArtifactVerification",
    "GroundedEvidenceRecord",
    "HypothesisPolicy",
    "ImplementationKind",
    "LedgerStatus",
    "Lifted",
    "LogicalOperator",
    "MarginalQTL",
    "MatrixCertificate",
    "MatrixKind",
    "MethodExecutionCertificate",
    "MethodExecutionWitness",
    "MissingDataPolicy",
    "MissingReason",
    "MissingWitness",
    "MolecularDistinguishabilityAudit",
    "MolecularPredictionWeight",
    "MolecularResolutionSet",
    "MolecularResolutionState",
    "ObservationCertificate",
    "OverlapClassification",
    "PhenotypeCompatibility",
    "PhenotypeCompatibilityContract",
    "PromotionDecision",
    "PromotionPolicy",
    "ReferenceParityStatus",
    "ReplicationAccounting",
    "RepresentationSensitivityClass",
    "ScientificCompanionV2",
    "ScientificInvariantError",
    "ScientificProblem",
    "ScientificResultV3",
    "SevenLedgerSuite",
    "Study",
    "StudyResult",
    "TemporalDesignKind",
    "ValidationWitness",
    "VariantUniverse",
    "__version__",
    "account_independent_replications",
    "align_signed_ld_matrix",
    "audit_handoff_payload",
    "audit_molecular_distinguishability",
    "build_study_083_companion",
    "cgr",
    "coloc",
    "compile_claim",
    "compute_content_cache_key",
    "core",
    "correlated_composite_stouffer",
    "detect_html_masquerade",
    "deterministic_shared_variants",
    "discover_capabilities",
    "evaluate_compound_claim",
    "evaluate_ledger_status",
    "evidence_saturation_audit",
    "information_loss_audit",
    "issue_execution_certificate",
    "ldsc",
    "magma",
    "mr",
    "rank_next_evidence_actions",
    "require_bar_increment_zero",
    "require_comparable_for_meta_analysis",
    "require_complete_panel",
    "require_disjoint",
    "require_marginal_qtl_for_mr_or_coloc",
    "require_truthful_method_identity",
    "resolve_competing_coloc_candidates",
    "resolve_geo_supplementary_files",
    "resolve_validation_state",
    "shared_single_signal_marginal_abf",
    "twas",
    "verify_downloaded_artifact",
    "verify_gate_evidence_artifact",
]
