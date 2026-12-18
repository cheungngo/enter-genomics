"""ATLAS-R6 CGR-Enter biological-context evidence adjudication (ADR-005, BAR_INCREMENT=0)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Sequence


@dataclass(frozen=True, slots=True)
class AtlasContextEvidence:
    context_id: str
    context_level: str
    source_atlas_id: str
    primary_gwas_id: str
    donor_ids: tuple[str, ...]
    method_id: str
    unresolved_alternatives: tuple[str, ...] = ()
    claim_ceiling: str = "MODEL_CONDITIONAL_ASSOCIATION"


def adjudicate_atlas_context(records: Sequence[AtlasContextEvidence]) -> dict[str, Any]:
    """Adjudicate contextual evidence without inflating independent GWAS/atlas/donor counts (ATLAS-INV-026)."""
    if not records:
        raise ValueError("At least one AtlasContextEvidence record is required.")
    methods = sorted({r.method_id for r in records})
    gwas_ids = sorted({r.primary_gwas_id for r in records})
    atlas_ids = sorted({r.source_atlas_id for r in records})
    donors = sorted({d for r in records for d in r.donor_ids})
    alternatives = sorted({a for r in records for a in r.unresolved_alternatives})
    return {
        "n_analysis_methods": len(methods),
        "n_primary_gwas": len(gwas_ids),
        "n_primary_atlases": len(atlas_ids),
        "n_unique_donors": len(donors),
        "method_agreement": "PRESENT" if len(methods) >= 2 else "SINGLE_METHOD",
        "independent_genetic_replication": "ESTABLISHED" if len(gwas_ids) >= 2 else "NOT_ESTABLISHED",
        "independent_atlas_replication": "ESTABLISHED" if (len(atlas_ids) >= 2 and len(donors) >= 2) else "NOT_ESTABLISHED",
        "unresolved_alternatives": alternatives,
        "causal_promotion_permitted": False,
        "clinical_promotion_permitted": False,
        "bar_increment": 0,
    }
