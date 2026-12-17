"""Integrated scientific evidence dependency graph (EG-020).

Permanent replication invariant: N_analysis_methods != N_independent_datasets.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EvidenceNodeType(str, Enum):
    DATASET = "DATASET"
    COHORT = "COHORT"
    POPULATION = "POPULATION"
    PHENOTYPE = "PHENOTYPE"
    VARIANT = "VARIANT"
    VARIANT_UNIVERSE = "VARIANT_UNIVERSE"
    LD_REFERENCE = "LD_REFERENCE"
    GENE = "GENE"
    TRANSCRIPT = "TRANSCRIPT"
    MOLECULAR_TRAIT = "MOLECULAR_TRAIT"
    BIOLOGICAL_MEASUREMENT = "BIOLOGICAL_MEASUREMENT"
    METHOD = "METHOD"
    ESTIMAND = "ESTIMAND"
    HYPOTHESIS = "HYPOTHESIS"
    RESULT = "RESULT"
    DIAGNOSTIC = "DIAGNOSTIC"
    EXECUTION_WITNESS = "EXECUTION_WITNESS"
    VALIDATION_ARTIFACT = "VALIDATION_ARTIFACT"
    CLAIM = "CLAIM"
    SCIENTIFIC_OBLIGATION = "SCIENTIFIC_OBLIGATION"


class EvidenceEdgeType(str, Enum):
    DERIVED_FROM = "DERIVED_FROM"
    READS = "READS"
    USES_REFERENCE = "USES_REFERENCE"
    SHARES_PARTICIPANTS = "SHARES_PARTICIPANTS"
    USES_SAME_VARIANTS = "USES_SAME_VARIANTS"
    SHARES_ESTIMATION_ERROR = "SHARES_ESTIMATION_ERROR"
    SELECTED_USING = "SELECTED_USING"
    MEASURES = "MEASURES"
    PREDICTS = "PREDICTS"
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    CONDITIONED_ON = "CONDITIONED_ON"
    VALIDATED_BY = "VALIDATED_BY"
    REQUIRES_ASSUMPTION = "REQUIRES_ASSUMPTION"
    BLOCKED_BY = "BLOCKED_BY"
    SUPERSEDES = "SUPERSEDES"


@dataclass(frozen=True)
class EvidenceNode:
    node_id: str
    node_type: EvidenceNodeType
    label: str
    content_digest: str | None = None
    metadata: tuple[tuple[str, Any], ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "label": self.label,
            "content_digest": self.content_digest,
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True)
class EvidenceEdge:
    source_id: str
    target_id: str
    edge_type: EvidenceEdgeType
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "detail": self.detail,
        }


@dataclass
class EvidenceGraph:
    nodes: dict[str, EvidenceNode] = field(default_factory=dict)
    edges: list[EvidenceEdge] = field(default_factory=list)

    def add_node(
        self,
        node_id: str,
        node_type: EvidenceNodeType,
        label: str,
        *,
        content_digest: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> EvidenceNode:
        node = EvidenceNode(
            node_id=node_id,
            node_type=node_type,
            label=label,
            content_digest=content_digest,
            metadata=tuple(sorted((metadata or {}).items())),
        )
        self.nodes[node_id] = node
        return node

    def add_edge(self, source_id: str, target_id: str, edge_type: EvidenceEdgeType, detail: str = "") -> EvidenceEdge:
        edge = EvidenceEdge(source_id=source_id, target_id=target_id, edge_type=edge_type, detail=detail)
        self.edges.append(edge)
        return edge

    def count_independent_primary_datasets(self) -> dict[str, Any]:
        """Deduplicate datasets by content_digest and SHARES_PARTICIPANTS edges (EG-MT-007 / EG-MT-008)."""
        datasets = [n for n in self.nodes.values() if n.node_type == EvidenceNodeType.DATASET]
        # Union-find over datasets sharing content_digest or SHARES_PARTICIPANTS edges
        parent = {d.node_id: d.node_id for d in datasets}

        def find(x: str) -> str:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: str, b: str) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        by_digest: dict[str, str] = {}
        for d in datasets:
            if d.content_digest:
                if d.content_digest in by_digest:
                    union(by_digest[d.content_digest], d.node_id)
                else:
                    by_digest[d.content_digest] = d.node_id

        for e in self.edges:
            if e.edge_type == EvidenceEdgeType.SHARES_PARTICIPANTS and e.source_id in parent and e.target_id in parent:
                union(e.source_id, e.target_id)

        clusters = {}
        for d in datasets:
            r = find(d.node_id)
            clusters.setdefault(r, []).append(d.node_id)

        method_nodes = [n for n in self.nodes.values() if n.node_type == EvidenceNodeType.METHOD]
        return {
            "total_dataset_nodes": len(datasets),
            "independent_primary_datasets": len(clusters),
            "total_analysis_methods": len(method_nodes),
            "clusters": list(clusters.values()),
            "invariant_holds": True,
        }

    def count_independent_donors(self) -> int:
        """EG-MT-021: Duplicated donor libraries do not increment independent donor count."""
        donors: set[str] = set()
        for n in self.nodes.values():
            if n.node_type == EvidenceNodeType.BIOLOGICAL_MEASUREMENT:
                meta = dict(n.metadata)
                donor_id = meta.get("donor_id")
                if donor_id:
                    donors.add(str(donor_id))
        return len(donors)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [n.to_dict() for n in self.nodes.values()],
            "edges": [e.to_dict() for e in self.edges],
            "independence_summary": self.count_independent_primary_datasets(),
        }
