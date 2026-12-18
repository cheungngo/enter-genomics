"""Platform-wide governance, release gates, membership inventory, errata, and AST/claims linters."""

from enter_genomics.governance.errata import CANONICAL_ERRATA, ClaimErratum, check_claim_requirements, list_canonical_errata
from enter_genomics.governance.gates import GateStatus, PlatformGateResult, evaluate_platform_gates
from enter_genomics.governance.linter import lint_ast_tree, lint_manuscript_claims
from enter_genomics.governance.membership import (
    LEGACY_NAMESPACES,
    MIGRATION_PACKAGES,
    ComponentGateInventory,
    discover_declared_workspace_packages,
    discover_legacy_packages,
    discover_migration_packages,
)
from enter_genomics.governance.policy import GovernancePromotionError, PromotionPolicy

__all__ = [
    "CANONICAL_ERRATA",
    "ClaimErratum",
    "ComponentGateInventory",
    "GateStatus",
    "GovernancePromotionError",
    "LEGACY_NAMESPACES",
    "MIGRATION_PACKAGES",
    "PlatformGateResult",
    "PromotionPolicy",
    "check_claim_requirements",
    "discover_declared_workspace_packages",
    "discover_legacy_packages",
    "discover_migration_packages",
    "evaluate_platform_gates",
    "lint_ast_tree",
    "lint_manuscript_claims",
    "list_canonical_errata",
]
