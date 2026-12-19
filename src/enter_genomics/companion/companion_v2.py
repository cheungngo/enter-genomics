"""Scientific Companion 2.0 (ENTER-SIS 4.0 / Section 16, inspired by enter.grok.me).

Implements hard study-filter isolation, grounded evidence retrieval, typed
connection graphs, formula provenance cards, a formal problem register,
non-premise conjectures, Develop proposal mode, and ceiling-preserving Plain mode.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__


class ConnectionEdgeKind(str, Enum):
    COMPUTATIONAL_DEPENDENCY = "COMPUTATIONAL_DEPENDENCY"
    BIOLOGICAL_HYPOTHESIS = "BIOLOGICAL_HYPOTHESIS"
    SHARED_DATASET = "SHARED_DATASET"
    CONTEXTUAL_LITERATURE = "CONTEXTUAL_LITERATURE"
    CONTRADICTORY_EVIDENCE = "CONTRADICTORY_EVIDENCE"
    UNRESOLVED = "UNRESOLVED"
    BLOCKED_INFERENCE = "BLOCKED_INFERENCE"


@dataclass(frozen=True)
class GroundedEvidenceRecord:
    record_id: str
    study_id: str
    entity: str
    summary: str
    method_id: str
    artifact_ref: str
    claim_ceiling: str
    plain_summary: str


@dataclass(frozen=True)
class ScientificProblem:
    problem_id: str
    question: str
    status: str
    open_obligations: tuple[str, ...]
    related_studies: tuple[str, ...]

    def can_close(self) -> bool:
        return len(self.open_obligations) == 0


@dataclass(frozen=True)
class ConnectionEdge:
    source: str
    target: str
    kind: ConnectionEdgeKind
    study_id: str
    label: str = ""


@dataclass
class ScientificCompanionV2:
    """Hard-filtered, source-grounded Scientific Companion 2.0."""

    records: list[GroundedEvidenceRecord] = field(default_factory=list)
    edges: list[ConnectionEdge] = field(default_factory=list)
    problems: list[ScientificProblem] = field(default_factory=list)
    conjectures: list[dict[str, Any]] = field(default_factory=list)
    formulas: dict[str, dict[str, Any]] = field(default_factory=dict)

    def ask_grounded(
        self,
        entity: str,
        *,
        selected_studies: Sequence[str] | None = None,
        plain: bool = False,
    ) -> dict[str, Any]:
        """Answer strictly from selected_studies (hard source filter: never leaks unselected studies)."""
        allowed = {s.upper() for s in selected_studies} if selected_studies is not None else None
        matched = [
            r for r in self.records
            if entity.upper() in r.entity.upper()
            and (allowed is None or r.study_id.upper() in allowed)
        ]
        statements = [
            {
                "record_id": r.record_id,
                "study_id": r.study_id,
                "text": r.plain_summary if plain else r.summary,
                "method_id": r.method_id,
                "artifact_ref": r.artifact_ref,
                "claim_ceiling": r.claim_ceiling,
            }
            for r in matched
        ]
        return {
            "companion_version": __version__,
            "sis_version": ENTER_SIS_VERSION,
            "mode": "plain" if plain else "grounded",
            "entity": entity,
            "selected_studies": sorted(allowed) if allowed is not None else "ALL_REGISTERED",
            "n_evidence_records": len(statements),
            "statements": statements,
            "bar_increment": BAR_INCREMENT,
        }

    def connections_graph(self, *, selected_studies: Sequence[str] | None = None) -> dict[str, Any]:
        allowed = {s.upper() for s in selected_studies} if selected_studies is not None else None
        filtered = [
            {
                "source": e.source,
                "target": e.target,
                "kind": e.kind.value,
                "study_id": e.study_id,
                "label": e.label,
            }
            for e in self.edges
            if allowed is None or e.study_id.upper() in allowed
        ]
        return {
            "edges": filtered,
            "blocked_count": sum(1 for e in filtered if e["kind"] == ConnectionEdgeKind.BLOCKED_INFERENCE.value),
            "bar_increment": BAR_INCREMENT,
        }

    def develop_proposal(
        self,
        *,
        hypothesis: str,
        required_evidence: Sequence[str],
        falsifiers: Sequence[str],
    ) -> dict[str, Any]:
        """Develop mode: explicitly tags generated proposals as PROPOSED, NOT_EXECUTED, NON_PREMISE."""
        return {
            "hypothesis": hypothesis,
            "required_evidence": list(required_evidence),
            "falsifiers": list(falsifiers),
            "status": "PROPOSED",
            "executed": False,
            "non_premise": True,
            "bar_increment": BAR_INCREMENT,
        }

    def close_problem(self, problem_id: str) -> dict[str, Any]:
        """Problems can only close when all formal obligations are satisfied."""
        for p in self.problems:
            if p.problem_id == problem_id:
                if not p.can_close():
                    return {
                        "problem_id": problem_id,
                        "closed": False,
                        "reason": f"Open obligations remain: {list(p.open_obligations)}",
                        "bar_increment": BAR_INCREMENT,
                    }
                return {"problem_id": problem_id, "closed": True, "bar_increment": BAR_INCREMENT}
        raise KeyError(f"Unknown problem_id: {problem_id}")


def build_study_083_companion() -> ScientificCompanionV2:
    """Pre-populated Companion 2.0 fixture for Benchmark Study Family 083DvA-D."""
    comp = ScientificCompanionV2()
    comp.records.extend([
        GroundedEvidenceRecord(
            record_id="083A-NMNAT2",
            study_id="083DvA",
            entity="NMNAT2",
            summary="Study 083DvA reported maximum brain cis-eQTL PP.H4 = 0.1207 across four evaluated outcomes; no convincing shared-signal evidence.",
            method_id="WAKEFIELD_COLOC_ABF",
            artifact_ref="studies/083_longevity/083dva/study.json",
            claim_ceiling="NO_SUPPORTED_SHARED_SIGNAL_IN_EVALUATED_MODEL",
            plain_summary="Evaluated brain expression analyses do not establish NMNAT2 as a shared longevity signal.",
        ),
        GroundedEvidenceRecord(
            record_id="083A-7Q22",
            study_id="083DvA",
            entity="7q22.3 CCDC71L PRKAR2B",
            summary="Aortic CCDC71L (PP.H4=0.9933) and PRKAR2B (PP.H4=0.9908) share rs12705390; unique causal gene unresolved.",
            method_id="DENSE_LOCUS_COLOC",
            artifact_ref="studies/083_longevity/083dva/study.json",
            claim_ceiling="PRIORITIZED_MOLECULAR_CANDIDATE",
            plain_summary="Both CCDC71L and PRKAR2B share a genetic signal in aorta at 7q22.3, so the data cannot distinguish which gene is causal.",
        ),
        GroundedEvidenceRecord(
            record_id="083C-GLP1R",
            study_id="083DvC",
            entity="GLP1R",
            summary="Pancreatic GLP1R-BMI PP.H4 = 0.8029; all nine MVMR mediation models fail conditional-F requirements (underidentified).",
            method_id="MVMR_CONDITIONAL_F",
            artifact_ref="studies/083_longevity/083dvc/study.json",
            claim_ceiling="RESIDUAL_MECHANISM_NOT_IDENTIFIED",
            plain_summary="Genetic regulation near GLP1R shares a signal with body weight, but the analysis cannot determine whether an independent lifespan effect exists.",
        ),
        GroundedEvidenceRecord(
            record_id="083D-NMNAT2",
            study_id="083DvD",
            entity="NMNAT2",
            summary="Study 083DvD did not evaluate NMNAT2 spatially (FEATURE_NOT_IN_PANEL in MERFISH; Visium unavailable).",
            method_id="SPATIAL_COVERAGE_AUDIT",
            artifact_ref="studies/083_longevity/083dvd/study.json",
            claim_ceiling="C0",
            plain_summary="NMNAT2 was not measured in the spatial MERFISH panel, so its spatial pattern was not evaluated.",
        ),
    ])
    comp.edges.extend([
        ConnectionEdge("rs12705390", "CCDC71L_eQTL", ConnectionEdgeKind.COMPUTATIONAL_DEPENDENCY, "083DvA", "Shared top eQTL"),
        ConnectionEdge("rs12705390", "PRKAR2B_eQTL", ConnectionEdgeKind.COMPUTATIONAL_DEPENDENCY, "083DvA", "Shared top eQTL"),
        ConnectionEdge("7q22.3_shared_locus", "Unique_causal_mediator", ConnectionEdgeKind.BLOCKED_INFERENCE, "083DvA", "Gene ambiguity"),
    ])
    comp.problems.extend([
        ScientificProblem("083-P01", "Why does NMNAT2 TWAS reconstruction differ from the reported result?", "Open", ("predictor_model_identity", "covariance_integrity"), ("083DvA",)),
        ScientificProblem("083-P02", "Can CCDC71L and PRKAR2B be distinguished at 7q22.3?", "Open", ("independent_molecular_instruments", "conditional_gene_separation"), ("083DvA", "083DvB")),
        ScientificProblem("083-P04", "Does GLP1R have a BMI-independent longevity effect?", "Underidentified", ("weak_iv_robust_mediation", "compatible_proxy_scale"), ("083DvC",)),
        ScientificProblem("083-P07", "Does NMNAT2 spatially covary with glutamatergic programs?", "Blocked by coverage", ("whole_transcriptome_spatial_dataset",), ("083DvD",)),
    ])
    comp.formulas["CORRELATED_GLS_IVW"] = {
        "expression": "beta_hat = (gamma^T Omega^{-1} gamma)^{-1} (gamma^T Omega^{-1} Gamma)",
        "assumptions": ["instrument_relevance", "ld_orientation_aligned", "compatible_exposure", "exclusion_restriction"],
        "does_not_establish": ["clinical_intervention_efficacy", "unique_biological_mechanism"],
    }
    return comp
