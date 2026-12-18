"""Cross-repository scientific contradiction engine (EG-022 / EG-MT-029)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ContradictionCategory(str, Enum):
    ASSOCIATION_WITHOUT_RESOLUTION = "ASSOCIATION_WITHOUT_RESOLUTION"
    TWAS_COLOC_DISAGREEMENT = "TWAS_COLOC_DISAGREEMENT"
    MR_COLOC_DISTINCT_SIGNALS = "MR_COLOC_DISTINCT_SIGNALS"
    INSUFFICIENT_JOINT_POSTERIOR = "INSUFFICIENT_JOINT_POSTERIOR"
    COVERAGE_LIMITED = "COVERAGE_LIMITED"
    MARGINAL_CONDITIONAL_CONFLICT = "MARGINAL_CONDITIONAL_CONFLICT"
    GENE_SNP_AMBIGUITY = "GENE_SNP_AMBIGUITY"
    ANCESTRY_HETEROGENEITY = "ANCESTRY_HETEROGENEITY"
    MEASUREMENT_DISAGREEMENT = "MEASUREMENT_DISAGREEMENT"
    DONOR_SENSITIVITY = "DONOR_SENSITIVITY"
    SAMPLE_DEPENDENCE = "SAMPLE_DEPENDENCE"
    MODEL_DEPENDENCE = "MODEL_DEPENDENCE"
    REFERENCE_DISAGREEMENT = "REFERENCE_DISAGREEMENT"
    TEMPORAL_UNIDENTIFIABILITY = "TEMPORAL_UNIDENTIFIABILITY"
    PREDICTION_WEIGHT_AS_QTL = "PREDICTION_WEIGHT_AS_QTL"
    ARTIFICIAL_INSTRUMENT_STRENGTH = "ARTIFICIAL_INSTRUMENT_STRENGTH"
    FALSE_REPLICATION_INCREMENT = "FALSE_REPLICATION_INCREMENT"
    SHARED_PARTICIPANT_BIAS = "SHARED_PARTICIPANT_BIAS"
    CROSS_PLATFORM_MEASUREMENT_FAILURE = "CROSS_PLATFORM_MEASUREMENT_FAILURE"
    FEATURE_SET_LEAKAGE = "FEATURE_SET_LEAKAGE"
    DECONVOLUTION_TARGET_LEAKAGE = "DECONVOLUTION_TARGET_LEAKAGE"
    TISSUE_SCOPE_MISMATCH = "TISSUE_SCOPE_MISMATCH"
    DISEASE_SCOPE_MISMATCH = "DISEASE_SCOPE_MISMATCH"
    UNVERIFIED_METHOD_IDENTITY = "UNVERIFIED_METHOD_IDENTITY"
    UNSUPPORTED_NONINFERIORITY = "UNSUPPORTED_NONINFERIORITY"
    NOMINAL_ONLY_PROMOTION = "NOMINAL_ONLY_PROMOTION"
    OBSERVED_NULL_AS_CAUSAL_EXPLANATION = "OBSERVED_NULL_AS_CAUSAL_EXPLANATION"
    PHARMACOVIGILANCE_AS_INCIDENCE = "PHARMACOVIGILANCE_AS_INCIDENCE"
    EXPRESSION_AS_DRUG_EXPOSURE = "EXPRESSION_AS_DRUG_EXPOSURE"
    STATIC_REPORT_CONTRADICTION = "STATIC_REPORT_CONTRADICTION"


@dataclass(frozen=True)
class ContradictionRecord:
    contradiction_id: str
    category: ContradictionCategory
    entity_id: str
    engines: tuple[str, ...]
    summary: str
    evidence_ids: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "contradiction_id": self.contradiction_id,
            "category": self.category.value,
            "entity_id": self.entity_id,
            "engines": list(self.engines),
            "summary": self.summary,
            "evidence_ids": list(self.evidence_ids),
        }


@dataclass
class ContradictionLog:
    """Append-only contradiction log — preserves prior tensions (EG-MT-029)."""

    _records: list[ContradictionRecord] = field(default_factory=list)

    def record(
        self,
        category: ContradictionCategory,
        entity_id: str,
        engines: tuple[str, ...],
        summary: str,
        evidence_ids: tuple[str, ...] = (),
    ) -> ContradictionRecord:
        cid = f"CONTRA-{len(self._records) + 1:04d}"
        rec = ContradictionRecord(
            contradiction_id=cid,
            category=category,
            entity_id=entity_id,
            engines=tuple(engines),
            summary=summary,
            evidence_ids=tuple(evidence_ids),
        )
        self._records.append(rec)
        return rec

    @property
    def records(self) -> tuple[ContradictionRecord, ...]:
        return tuple(self._records)

    def to_list(self) -> list[dict[str, Any]]:
        return [r.to_dict() for r in self._records]
