"""ENTER-Genomics: Unified computational genomics and scientific evidence-governance platform."""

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
from enter_genomics.capabilities import discover_capabilities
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
from enter_genomics.contracts.lineage import DatasetLineage, OverlapClassification, ReplicationAccounting, account_independent_replications
from enter_genomics.contracts.missingness import MissingDataPolicy
from enter_genomics.contracts.molecular import MarginalQTL, MolecularPredictionWeight, require_marginal_qtl_for_mr_or_coloc
from enter_genomics.contracts.validation_witness import MethodExecutionWitness, ValidationWitness, resolve_validation_state
from enter_genomics.governance.hypothesis_policy import HypothesisPolicy, LogicalOperator, evaluate_compound_claim
from enter_genomics.governance.policy import PromotionDecision, PromotionPolicy
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__

__all__ = [
    "BAR_INCREMENT",
    "CapabilityUnavailableError",
    "CanonicalVariant",
    "ENTER_SIS_VERSION",
    "Lifted",
    "MatrixCertificate",
    "MatrixKind",
    "MissingReason",
    "MissingWitness",
    "ScientificResultV3",
    "Study",
    "StudyResult",
    "VariantUniverse",
    "__version__",
    "cgr",
    "coloc",
    "core",
    "discover_capabilities",
    "ldsc",
    "magma",
    "mr",
    "DatasetLineage",
    "HypothesisPolicy",
    "LogicalOperator",
    "MarginalQTL",
    "MethodExecutionWitness",
    "MissingDataPolicy",
    "MolecularPredictionWeight",
    "OverlapClassification",
    "PromotionDecision",
    "PromotionPolicy",
    "ReplicationAccounting",
    "ScientificInvariantError",
    "ValidationWitness",
    "account_independent_replications",
    "evaluate_compound_claim",
    "require_bar_increment_zero",
    "require_complete_panel",
    "require_disjoint",
    "require_marginal_qtl_for_mr_or_coloc",
    "resolve_validation_state",
    "twas",
]
