"""ENTER-Genomics New Algorithmic Results (Revision 1: EG-ALG-09B through EG-ALG-21).

All 14 algorithms are quarantined under ADR-005 (``experimental=True``,
``adr_005_quarantined=True``, ``BAR_INCREMENT = 0``) until independent proof review
and empirical validation are completed.
"""

from __future__ import annotations

from enter_genomics.algorithms.conflicts import (
    extract_minimal_convex_conflict,
    interval_incompatibility_radius,
)
from enter_genomics.algorithms.consensus_and_capacity import (
    RobustnessRadiusResult,
    budget_retained_explanations,
    certified_independence_capacity,
    claim_ceiling_meet,
    compute_robustness_radius,
    dependence_robust_exclusion_bound,
    exact_dependence_lp_bound,
    joint_law_ambiguity_certificate,
)
from enter_genomics.algorithms.resolution_and_geometry import (
    exact_target_resolution_interval,
    metric_aware_target_coverage,
    noise_aware_target_resolution,
    one_observation_refinement_gain,
    reference_sign_breakdown_radius,
    subset_refinement_gain,
    unified_resolution_certificate,
)

ALGORITHM_CATALOG: tuple[dict[str, str], ...] = (
    {"id": "EG-ALG-09B", "name": "ENTER-RCONSENSUS", "status": "EXPERIMENTAL_ADR_005", "summary": "Minimum evidence-source disruption radius"},
    {"id": "EG-ALG-10B", "name": "ENTER-REPCAP", "status": "EXPERIMENTAL_ADR_005", "summary": "Certified lower and upper independence capacities"},
    {"id": "EG-ALG-11B", "name": "ENTER-REFBREAK", "status": "EXPERIMENTAL_ADR_005", "summary": "Reference sign-breakdown radius with quadratic remainder"},
    {"id": "EG-ALG-12B", "name": "ENTER-TRES", "status": "EXPERIMENTAL_ADR_005", "summary": "Sharp target identification interval under bounded latent norm"},
    {"id": "EG-ALG-12C", "name": "ENTER-NRES", "status": "EXPERIMENTAL_ADR_005", "summary": "Noise-aware optimal linear recovery radius"},
    {"id": "EG-ALG-13B", "name": "ENTER-ASSUMPTION-GAP", "status": "EXPERIMENTAL_ADR_005", "summary": "Exact uniform and weighted assumption conflict radius"},
    {"id": "EG-ALG-14B", "name": "ENTER-MINCONFLICT", "status": "EXPERIMENTAL_ADR_005", "summary": "Helly-bounded minimal convex contradiction witness"},
    {"id": "EG-ALG-15B", "name": "ENTER-MINREFINE", "status": "EXPERIMENTAL_ADR_005", "summary": "Exact refinement gain and non-submodular synergy detector"},
    {"id": "EG-ALG-16B", "name": "ENTER-CLAIM-MEET", "status": "EXPERIMENTAL_ADR_005", "summary": "Compositional claim-ceiling algebra and denial certificates"},
    {"id": "EG-ALG-17", "name": "ENTER-EXCLUSION-CERT", "status": "EXPERIMENTAL_ADR_005", "summary": "Arbitrary-dependence Markov exclusion error certificate"},
    {"id": "EG-ALG-18", "name": "ENTER-DEPENDENCE-LP", "status": "EXPERIMENTAL_ADR_005", "summary": "Sharp dependence LP and independently verified dual certificate"},
    {"id": "EG-ALG-19", "name": "ENTER-JOINTSET", "status": "EXPERIMENTAL_ADR_005", "summary": "Fréchet-Hoeffding binary joint-law ambiguity certificate"},
    {"id": "EG-ALG-20", "name": "ENTER-METRIC-RESOLVE", "status": "EXPERIMENTAL_ADR_005", "summary": "Metric-aware representation-invariant target coverage"},
    {"id": "EG-ALG-21", "name": "ENTER-URC", "status": "EXPERIMENTAL_ADR_005", "summary": "Unified resolution-noise-representation certificate"},
)

__all__ = [
    "ALGORITHM_CATALOG",
    "RobustnessRadiusResult",
    "budget_retained_explanations",
    "certified_independence_capacity",
    "claim_ceiling_meet",
    "compute_robustness_radius",
    "dependence_robust_exclusion_bound",
    "exact_dependence_lp_bound",
    "exact_target_resolution_interval",
    "extract_minimal_convex_conflict",
    "interval_incompatibility_radius",
    "joint_law_ambiguity_certificate",
    "metric_aware_target_coverage",
    "noise_aware_target_resolution",
    "one_observation_refinement_gain",
    "reference_sign_breakdown_radius",
    "subset_refinement_gain",
    "unified_resolution_certificate",
]
