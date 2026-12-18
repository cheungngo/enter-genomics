"""SHIELD-R1 Spectator-LAVA local genetic architecture and external-dependence contracts (ADR-005 quarantined)."""

from enter_genomics.contracts.shield.local_architecture import (
    DistributionSensitivityAudit,
    LocalGeneticArchitectureEvidenceV1,
    SpectatorDependenceAssessment,
    SpectatorStatus,
    assess_local_correlation,
)

RESEARCH_ID = "SHIELD-R1"
EXPERIMENTAL = True
PROMOTABLE = False
from enter_ldsc.types import BAR_INCREMENT

__all__ = [
    "BAR_INCREMENT",
    "DistributionSensitivityAudit",
    "EXPERIMENTAL",
    "LocalGeneticArchitectureEvidenceV1",
    "PROMOTABLE",
    "RESEARCH_ID",
    "SpectatorDependenceAssessment",
    "SpectatorStatus",
    "assess_local_correlation",
]
