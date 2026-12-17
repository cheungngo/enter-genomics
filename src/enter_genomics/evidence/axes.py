"""Twelve independent multidimensional evidence axes (EG-021)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_genomics.version import BAR_INCREMENT


@dataclass(frozen=True)
class EvidenceAxes:
    entity_id: str
    a1_data_availability: str = "NOT_EVALUATED"
    a2_measurement_validity: str = "NOT_EVALUATED"
    a3_genetic_association: str = "NOT_EVALUATED"
    a4_genetic_architecture: str = "NOT_EVALUATED"
    a5_gene_pathway_association: str = "NOT_EVALUATED"
    a6_molecular_association: str = "NOT_EVALUATED"
    a7_fine_mapping: str = "NOT_EVALUATED"
    a8_colocalization: str = "NOT_EVALUATED"
    a9_causal_identification: str = "UNRESOLVED"
    a10_biological_context: str = "NOT_EVALUATED"
    a11_independent_replication: str = "NOT_ESTABLISHED"
    a12_clinical_evidence: str = "NOT_EVALUATED"
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")
        if self.a12_clinical_evidence not in {"NOT_EVALUATED", "EXTERNAL_REVIEWED_CLINICAL_EVIDENCE"}:
            raise ValueError(
                "Computational engines cannot promote clinical_evidence; only NOT_EVALUATED or EXTERNAL_REVIEWED_CLINICAL_EVIDENCE allowed."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "data_availability": self.a1_data_availability,
            "measurement_validity": self.a2_measurement_validity,
            "association": self.a3_genetic_association,
            "genetic_architecture": self.a4_genetic_architecture,
            "gene_mapping": self.a5_gene_pathway_association,
            "molecular_association": self.a6_molecular_association,
            "fine_mapping": self.a7_fine_mapping,
            "colocalization": self.a8_colocalization,
            "causal_identification": self.a9_causal_identification,
            "biological_context": self.a10_biological_context,
            "independent_replication": self.a11_independent_replication,
            "clinical_evidence": self.a12_clinical_evidence,
            "bar_increment": self.bar_increment,
        }
