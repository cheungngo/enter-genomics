"""Section 24.1 & MR-405–MR-466: Identification-first MRStudy orchestrator.

Enforces:
- MR-405: Zero silent synthetic substitution in empirical studies.
- MR-406: Isolated MR-cML result conversion (zero IVW contamination).
- MR-407: Sample-overlap-aware covariance provenance and unknown-overlap policies.
- MR-408: Manifest-authoritative ExecutionPlan.
- MR-413: Mandatory execution witness for every requested estimator.
- MR-426: Method-indexed assumption ledgers.
- MR-427: Typed DiagnosticStatus (unavailable != negative).
- MR-428: Registered primary HypothesisFamily.
- MR-437, MR-451, MR-453, MR-465, MR-466: EquivalenceWitness, ClosureLedger, Obligations, and EvidenceIdentity.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from enter_mr.audit.evidence_ledger import (
    EvidenceIndependenceLedger,
    EvidenceView,
    PrimaryEvidenceIdentity,
)
from enter_mr.calibration.synthetic import generate_synthetic_scenario
from enter_mr.classical.ivw import ivw_estimate
from enter_mr.classical.sensitivity import egger_regression, weighted_median, weighted_mode
from enter_mr.classical.weak import AndersonRubinResult, anderson_rubin_test
from enter_mr.contracts.assumptions import AssumptionState, MethodAssumptionRegistry
from enter_mr.contracts.manifest import StudyManifest, StudyMode, UnsupportedStudyModeError
from enter_mr.contracts.missingness import BAR_INCREMENT
from enter_mr.contracts.obligations import (
    EvidenceContribution,
    IdentificationClosureLedger,
    OperationalCheckProgress,
    build_default_obligations,
)
from enter_mr.contracts.results import ExecutionWitness, MRResult, WitnessExecutionStatus
from enter_mr.identification.equivalence import (
    DiagnosticStatus,
    ObservationalEquivalenceReport,
    audit_observational_equivalence,
    construct_equivalence_witness,
)
from enter_mr.identification.geometry import IdentificationReport, audit_design
from enter_mr.ingest.cohorts import CohortNode, CohortRole, OverlapState, SampleOverlapGraph
from enter_mr.ingest.covariance import (
    CovarianceOrigin,
    JointAssociationCovariance,
    UnknownOverlapPolicy,
)
from enter_mr.ingest.harmonize import HarmonizedPair, harmonize_summary_stats
from enter_mr.ingest.schema import (
    AssociationRecord,
    InputCertificate,
    StudyMetadata,
    SumstatsTable,
    VariantIdentity,
)
from enter_mr.instruments.selection import (
    SelectionHistory,
    SelectionPolicy,
    select_instruments_exposure_only,
)
from enter_mr.multioutcome.multiplicity import HypothesisFamily, adjust_multiplicity
from enter_mr.numerical.linalg import canonical_sha256
from enter_mr.reporting.bundle import write_study_bundle
from enter_mr.reporting.companion import render_scientific_companion
from enter_mr.reporting.strobe import build_strobe_mr_checklist
from enter_mr.robust.adapters import convert_cml_to_mr_result, debiased_ivw, run_mr_cml_reference
from enter_mr.sensitivity.frontier import PleiotropySensitivityFrontier, compute_pleiotropy_frontier
from enter_mr.workflow.planner import ExecutionPlan, compile_execution_plan


def load_sumstats_file(path: str | Path, *, default_trait: str, default_cohort: str) -> SumstatsTable:
    """Load an empirical summary-statistics table from JSON, CSV, or TSV (MR-405)."""
    fpath = Path(path)
    if not fpath.exists():
        raise FileNotFoundError(f"Registered empirical input file not found: {fpath}")
    suffix = fpath.suffix.lower()
    if suffix == ".json":
        raw = json.loads(fpath.read_text(encoding="utf-8"))
        meta_d = raw.get("metadata", {})
        meta = StudyMetadata(
            trait_id=str(meta_d.get("trait_id", default_trait)),
            cohort_id=str(meta_d.get("cohort_id", default_cohort)),
            ancestry=str(meta_d.get("ancestry", "EUR")),
            effect_scale=str(meta_d.get("effect_scale", "standard_deviation")),
        )
        rows = raw.get("records", [])
    elif suffix in (".tsv", ".csv"):
        delim = "\t" if suffix == ".tsv" else ","
        meta = StudyMetadata(
            trait_id=default_trait,
            cohort_id=default_cohort,
            ancestry="EUR",
            effect_scale="standard_deviation",
        )
        with fpath.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter=delim))
    else:
        raise ValueError(f"Unsupported empirical summary-statistics format: {suffix!r}")

    records: list[AssociationRecord] = []
    for idx, row in enumerate(rows):
        var = VariantIdentity(
            genome_build=str(row.get("genome_build", "GRCh38")),
            chromosome=str(row["chromosome"]),
            position=int(row["position"]),
            reference_allele=str(row.get("reference_allele", row["other_allele"])),
            alternate_allele=str(row.get("alternate_allele", row["effect_allele"])),
            rsid=str(row.get("rsid", f"var_{idx + 1}")),
        )
        records.append(
            AssociationRecord(
                variant=var,
                effect_allele=str(row["effect_allele"]),
                other_allele=str(row["other_allele"]),
                beta=float(row["beta"]),
                standard_error=float(row["standard_error"]),
                effect_allele_frequency=float(row.get("effect_allele_frequency", 0.3)),
                sample_size=int(row.get("sample_size", 50_000)),
                locus_id=str(row.get("locus_id", f"locus_{idx + 1}")),
            )
        )
    if not records:
        raise ValueError(f"Empirical input file {fpath} contains zero association records.")
    return SumstatsTable(metadata=meta, records=tuple(records))


class MRStudy:
    """Identification-first Mendelian randomization study orchestrator (MR-405–MR-466)."""

    def __init__(
        self,
        manifest: StudyManifest,
        exposure: SumstatsTable | None = None,
        outcome: SumstatsTable | None = None,
        *,
        manifest_dir: str | Path | None = None,
    ) -> None:
        self.manifest = manifest
        self.plan: ExecutionPlan = compile_execution_plan(manifest)
        self.manifest_dir = Path(manifest_dir) if manifest_dir is not None else Path.cwd()
        mode = manifest.study_mode

        if mode == StudyMode.SYNTHETIC_VALIDATION or mode == StudyMode.CALIBRATION:
            if exposure is not None and outcome is not None:
                self.exposure = exposure
                self.outcome = outcome
            else:
                if (exposure is None) != (outcome is None):
                    raise ValueError(
                        "Supplying only one table is forbidden; provide both tables or omit both in synthetic mode (MR-405)."
                    )
                scenario_id = self.plan.scenario_id or "SIM-002"
                n_snps = int(manifest.raw.get("synthetic", {}).get("n_snps", 30))
                syn = generate_synthetic_scenario(scenario_id, n_snps=n_snps, seed=self.plan.seed)
                self.exposure = syn.exposure_table
                self.outcome = syn.outcome_table
        elif mode == StudyMode.EMPIRICAL:
            if exposure is not None and outcome is not None:
                self.exposure = exposure
                self.outcome = outcome
            else:
                if (exposure is None) != (outcome is None):
                    raise ValueError(
                        "Empirical study cannot mix a single real table with synthetic substitution (MR-405)."
                    )
                inp = manifest.raw.get("inputs", {})
                exp_path = inp.get("exposure_path")
                out_path = inp.get("outcome_path")
                if not exp_path or not out_path:
                    raise FileNotFoundError(
                        "Empirical study manifest must declare both inputs.exposure_path and inputs.outcome_path; "
                        "automatic synthetic substitution is prohibited (MR-405)."
                    )
                ep = Path(exp_path)
                op = Path(out_path)
                if not ep.is_absolute():
                    ep = self.manifest_dir / ep
                if not op.is_absolute():
                    op = self.manifest_dir / op
                self.exposure = load_sumstats_file(
                    ep,
                    default_trait=manifest.estimand.exposure_id,
                    default_cohort="EMPIRICAL_EXPOSURE",
                )
                self.outcome = load_sumstats_file(
                    op,
                    default_trait=manifest.estimand.outcome_id,
                    default_cohort="EMPIRICAL_OUTCOME",
                )
        elif mode == StudyMode.REFERENCE_COMPARISON:
            if exposure is None or outcome is None:
                raise ValueError("Reference comparison mode requires explicit exposure and outcome tables.")
            self.exposure = exposure
            self.outcome = outcome
        else:
            raise UnsupportedStudyModeError(f"Unsupported study mode: {mode!r}")

        self.input_certificates: dict[str, InputCertificate] = {}
        self.selected_exposure: SumstatsTable | None = None
        self.selection_history: SelectionHistory | None = None
        self.harmonized: HarmonizedPair | None = None
        self.overlap_graph = SampleOverlapGraph()
        self.covariance: JointAssociationCovariance | None = None
        self.overlap_sensitivity: list[dict[str, Any]] = []
        self.identification: IdentificationReport | None = None
        self.results: dict[str, MRResult] = {}
        self.assumption_registry = MethodAssumptionRegistry()
        self.execution_witnesses: list[ExecutionWitness] = []
        self.weak_result: AndersonRubinResult | None = None
        self.sensitivity_frontier: PleiotropySensitivityFrontier | None = None
        self.equivalence: ObservationalEquivalenceReport | None = None
        self.evidence_ledger = EvidenceIndependenceLedger()

    @classmethod
    def from_manifest(
        cls,
        path: str | Path,
        *,
        exposure: SumstatsTable | None = None,
        outcome: SumstatsTable | None = None,
    ) -> MRStudy:
        p = Path(path)
        return cls(
            StudyManifest.from_file(p),
            exposure=exposure,
            outcome=outcome,
            manifest_dir=p.parent,
        )

    def validate_inputs(self) -> dict[str, InputCertificate]:
        self.input_certificates["exposure"] = self.exposure.validate()
        self.input_certificates["outcome"] = self.outcome.validate()
        self.overlap_graph.add_node(
            CohortNode(self.exposure.metadata.cohort_id, CohortRole.EXPOSURE_ESTIMATION_GWAS)
        )
        self.overlap_graph.add_node(CohortNode(self.outcome.metadata.cohort_id, CohortRole.OUTCOME_GWAS))

        ov_cfg = self.manifest.raw.get("sample_overlap", {})
        declared_state = str(ov_cfg.get("state", "unknown_overlap")).lower()
        if declared_state == "verified_independent":
            ov_state = OverlapState.VERIFIED_DISJOINT
            prov = str(ov_cfg.get("provenance", "verified_independent_cohorts"))
        elif declared_state == "known_overlap":
            ov_state = OverlapState.VERIFIED_PARTIAL_OVERLAP
            prov = str(ov_cfg.get("provenance", "declared_known_overlap"))
        else:
            ov_state = OverlapState.UNKNOWN_OVERLAP
            prov = "default_unverified_until_declared"

        self.overlap_graph.set_overlap(
            self.exposure.metadata.cohort_id,
            self.outcome.metadata.cohort_id,
            ov_state,
            provenance=prov,
        )
        return dict(self.input_certificates)

    def select_instruments(self, policy: SelectionPolicy | None = None) -> SelectionHistory:
        pol = policy or self.plan.selection_policy
        self.selected_exposure, self.selection_history = select_instruments_exposure_only(self.exposure, pol)
        return self.selection_history

    def harmonize(self) -> HarmonizedPair:
        if not self.input_certificates:
            self.validate_inputs()
        exp_table = self.selected_exposure if self.selected_exposure is not None else self.exposure
        self.harmonized = harmonize_summary_stats(exp_table, self.outcome)

        ov_cfg = self.manifest.raw.get("sample_overlap", {})
        declared_state = str(ov_cfg.get("state", "unknown_overlap")).lower()
        if declared_state == "verified_independent":
            self.covariance = JointAssociationCovariance.independent_diagonal(
                self.harmonized.se_gamma,
                self.harmonized.se_Gamma,
                origin=CovarianceOrigin.VERIFIED_INDEPENDENCE,
                provenance="verified_independent_samples",
            )
        elif declared_state == "known_overlap":
            rho_xy = float(ov_cfg.get("rho_xy", 0.0))
            self.covariance = JointAssociationCovariance.independent_diagonal(
                self.harmonized.se_gamma,
                self.harmonized.se_Gamma,
                rho_xy=rho_xy,
                origin=CovarianceOrigin.EMPIRICALLY_ESTIMATED,
                provenance=f"known_overlap_rho_xy={rho_xy}",
            )
        else:
            # Unknown sample overlap: enforce MR-407 unknown_overlap_policy!
            if self.plan.unknown_overlap_policy == UnknownOverlapPolicy.FAIL_CLOSED:
                raise ValueError(
                    "Sample overlap is UNKNOWN and sample_overlap.unknown_policy is 'fail_closed' (MR-407)."
                )
            self.covariance = JointAssociationCovariance.independent_diagonal(
                self.harmonized.se_gamma,
                self.harmonized.se_Gamma,
                origin=CovarianceOrigin.UNKNOWN,
                provenance="unknown_overlap_exploratory_diagonal_unverified",
            )
            if self.plan.unknown_overlap_policy == UnknownOverlapPolicy.REGISTERED_SENSITIVITY_ANALYSIS:
                self.overlap_sensitivity = [
                    {
                        "rho_xy": rho,
                        "origin": CovarianceOrigin.SENSITIVITY_SCENARIO.value,
                        "covariance_digest": JointAssociationCovariance.independent_diagonal(
                            self.harmonized.se_gamma,
                            self.harmonized.se_Gamma,
                            rho_xy=rho,
                            origin=CovarianceOrigin.SENSITIVITY_SCENARIO,
                            provenance=f"overlap_sensitivity_rho={rho}",
                        ).to_dict()["sigma_xy_digest"],
                    }
                    for rho in (0.0, 0.25, 0.50)
                ]
        return self.harmonized

    def audit_identification(self) -> IdentificationReport:
        if self.harmonized is None:
            self.harmonize()
        if self.harmonized is None:
            raise RuntimeError("Harmonization failed to produce a HarmonizedPair.")
        self.identification = audit_design(
            self.harmonized.gamma,
            self.harmonized.se_gamma,
            se_outcome=self.harmonized.se_Gamma,
            covariance=self.covariance,
            estimand=self.manifest.estimand,
            exposure_names=(self.manifest.estimand.exposure_id,),
        )
        return self.identification

    def estimate(self, methods: list[str] | None = None) -> dict[str, MRResult]:
        if self.identification is None:
            self.audit_identification()
        if self.harmonized is None or self.identification is None:
            raise RuntimeError("HarmonizedPair and IdentificationReport are required before estimation.")

        chosen = list(methods) if methods is not None else list(self.plan.all_estimation_methods)
        if not chosen:
            raise ValueError("No estimators requested; ENTER-MR will not silently substitute defaults (MR-408).")

        h = self.harmonized
        est = self.manifest.estimand
        seed = self.plan.seed
        in_digest = canonical_sha256(
            {
                "exposure_cert": self.input_certificates["exposure"].content_digest,
                "outcome_cert": self.input_certificates["outcome"].content_digest,
                "n_harmonized": len(h.gamma),
            }
        )
        ev_identity = PrimaryEvidenceIdentity(
            dataset_id=f"{self.exposure.metadata.trait_id}->{self.outcome.metadata.trait_id}",
            release_id=self.manifest.schema_version,
            phenotype_id=f"{est.exposure_id}->{est.outcome_id}",
            cohort_ids=(self.exposure.metadata.cohort_id, self.outcome.metadata.cohort_id),
            sample_definition_hash=canonical_sha256(
                {"exp_cohort": self.exposure.metadata.cohort_id, "out_cohort": self.outcome.metadata.cohort_id}
            ),
            summary_statistics_hash=canonical_sha256(
                {
                    "exp": self.input_certificates["exposure"].content_digest,
                    "out": self.input_certificates["outcome"].content_digest,
                }
            ),
            overlap_status=self.covariance.origin.value if self.covariance else "unknown",
        )

        for m in chosen:
            if m == "ivw":
                res = ivw_estimate(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est, locus_ids=h.locus_ids)
                fam = "no_pleiotropy"
                backend = "enter_mr.classical.ivw"
            elif m == "egger":
                res = egger_regression(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est)
                fam = "inside"
                backend = "enter_mr.classical.sensitivity.egger_regression"
            elif m == "weighted_median":
                res = weighted_median(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est, seed=seed)
                fam = "majority_valid"
                backend = "enter_mr.classical.sensitivity.weighted_median"
            elif m == "weighted_mode":
                res = weighted_mode(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est, seed=seed)
                fam = "plurality_valid"
                backend = "enter_mr.classical.sensitivity.weighted_mode"
            elif m == "debiased_ivw":
                res = debiased_ivw(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est)
                fam = "many_weak_valid"
                backend = "enter_mr.robust.adapters.debiased_ivw"
            elif m == "mr_cml":
                cml = run_mr_cml_reference(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma, est)
                res = convert_cml_to_mr_result(cml, est, self.identification.status)
                fam = "plurality_cml"
                backend = "enter_mr.robust.adapters.run_mr_cml_reference"
            else:
                raise ValueError(f"Unsupported estimator in MRStudy.estimate: {m!r}")

            # Propagate unknown-overlap covariance provenance into method assumption ledger (MR-407, MR-426)
            if self.covariance is not None and self.covariance.origin == CovarianceOrigin.UNKNOWN:
                res.assumptions.set(
                    "sample_independence",
                    AssumptionState.UNKNOWN,
                    "Sample overlap is unknown; independence is NOT verified (MR-407).",
                    True,
                )

            # Ensure every requested estimator carries an explicit ExecutionWitness (MR-413)
            if res.execution_witness is None:
                wit = ExecutionWitness(
                    operation=m,
                    requested_backend="native",
                    resolved_backend=backend,
                    execution_status=WitnessExecutionStatus.EXECUTED
                    if res.effect.is_observed
                    else WitnessExecutionStatus.UNAVAILABLE,
                    fallback_used=False,
                    input_digest=in_digest,
                    output_digest=canonical_sha256(res.effect.to_dict()),
                    reference_validation="NOT_RUN",
                )
                res = MRResult(
                    method_id=res.method_id,
                    implementation_kind=res.implementation_kind,
                    estimand=res.estimand,
                    effect=res.effect,
                    standard_error=res.standard_error,
                    p_value=res.p_value,
                    confidence_set=res.confidence_set,
                    identification=res.identification,
                    assumptions=res.assumptions,
                    instrument_strength=res.instrument_strength,
                    heterogeneity=res.heterogeneity,
                    selection_history=res.selection_history,
                    sensitivity=res.sensitivity,
                    reference_validation=res.reference_validation,
                    execution_witness=wit,
                    claim_ceiling="RESTRICTED_UNKNOWN_OVERLAP"
                    if (self.covariance and self.covariance.origin == CovarianceOrigin.UNKNOWN)
                    else res.claim_ceiling,
                    bar_increment=BAR_INCREMENT,
                    diagnostics=res.diagnostics,
                )

            self.results[m] = res
            self.assumption_registry.register(m, res.assumptions)
            if res.execution_witness is not None:
                self.execution_witnesses.append(res.execution_witness)

            self.evidence_ledger.register(
                EvidenceView(
                    estimator_id=m,
                    implementation_backend=res.implementation_kind.value,
                    assumption_family=fam,
                    gwas_source_id=f"{self.exposure.metadata.trait_id}->{self.outcome.metadata.trait_id}",
                    cohort_id=f"{self.exposure.metadata.cohort_id}+{self.outcome.metadata.cohort_id}",
                    population_id=est.population_id,
                    evidence_identity=ev_identity,
                )
            )
        return dict(self.results)

    def run_sensitivity(self, *, direct_effect_budget: float = 0.05) -> dict[str, Any]:
        if self.harmonized is None:
            self.harmonize()
        if self.harmonized is None:
            raise RuntimeError("HarmonizedPair is required for sensitivity analysis.")
        h = self.harmonized
        self.weak_result = anderson_rubin_test(h.gamma, h.se_gamma, h.Gamma, h.se_Gamma)
        self.sensitivity_frontier = compute_pleiotropy_frontier(h.gamma, h.Gamma, delta=direct_effect_budget)

        ivw_res = self.results.get("ivw")
        primary_sig = bool(ivw_res and ivw_res.p_value.is_observed and ivw_res.p_value.unwrap() < 0.05)

        # MR-427: Typed DiagnosticStatus — never treat missing heterogeneity as NOT_DETECTED!
        if ivw_res is None or "heterogeneity_p" not in ivw_res.heterogeneity:
            het_status = DiagnosticStatus.NOT_RUN
        else:
            het_p = ivw_res.heterogeneity["heterogeneity_p"]
            if het_p is None:
                het_status = DiagnosticStatus.UNAVAILABLE
            elif float(het_p) < 0.05:
                het_status = DiagnosticStatus.DETECTED
            else:
                het_status = DiagnosticStatus.NOT_DETECTED

        eq_wit = None
        if ivw_res is not None and ivw_res.effect.is_observed:
            eq_wit = construct_equivalence_witness(
                h.gamma,
                h.Gamma,
                reference_theta=ivw_res.effect.unwrap(),
                alternative_theta=0.0,
            )

        self.equivalence = audit_observational_equivalence(
            primary_null_rejected=primary_sig,
            heterogeneity_status=het_status,
            equivalence_witness=eq_wit,
        )
        return {
            "anderson_rubin": self.weak_result.to_dict(),
            "pleiotropy_frontier": self.sensitivity_frontier.to_dict(),
            "observational_equivalence": self.equivalence.to_dict(),
            "overlap_sensitivity": self.overlap_sensitivity,
        }

    def build_closure_ledger(self) -> IdentificationClosureLedger:
        """MR-451, MR-452 & MR-453: Build IdentificationClosureLedger and OBL-01–OBL-07 obligations."""
        ov_verified = bool(self.covariance and self.covariance.origin == CovarianceOrigin.VERIFIED_INDEPENDENCE)
        has_het = bool(self.results.get("ivw") and "heterogeneity_p" in self.results["ivw"].heterogeneity)
        ev_sum = self.evidence_ledger.summary()
        obligations = build_default_obligations(
            overlap_verified=ov_verified,
            reference_validated=False,
            calibration_passed=False,
            weak_iv_run=self.weak_result is not None,
            independent_replications=int(ev_sum.get("n_external_replications", 0)),
            has_heterogeneity_diagnostic=has_het,
        )
        ops = (
            OperationalCheckProgress("Estimand specified", 1, 1, "COMPLETE"),
            OperationalCheckProgress("Alleles harmonized", 1 if self.harmonized else 0, 1, "COMPLETE" if self.harmonized else "PENDING"),
            OperationalCheckProgress("Selection frozen", 1 if self.selection_history else 0, 1, "COMPLETE" if self.selection_history else "PENDING"),
            OperationalCheckProgress("Identification geometry audited", 1 if self.identification else 0, 1, "COMPLETE" if self.identification else "PENDING"),
            OperationalCheckProgress("Overlap provenance verified", 1 if ov_verified else 0, 1, "COMPLETE" if ov_verified else "UNVERIFIED"),
            OperationalCheckProgress("Weak-IV confidence set computed", 1 if self.weak_result else 0, 1, "COMPLETE" if self.weak_result else "PENDING"),
            OperationalCheckProgress("Execution witnesses recorded", len(self.execution_witnesses), max(1, len(self.results)), "COMPLETE" if len(self.execution_witnesses) == len(self.results) else "INCOMPLETE"),
        )
        noncounting = (
            {
                "contribution": EvidenceContribution.RECORDED_NONCOUNTING.value,
                "item": f"{len(self.results)} estimators executed on {ev_sum['n_GWAS_sources']} GWAS source(s)",
                "rule": "Estimator agreement across identical GWAS does not count as independent replication (ENT315).",
            },
        )
        return IdentificationClosureLedger(
            operational_checks=ops,
            obligations=obligations,
            noncounting_records=noncounting,
            causal_interpretation="MODEL_CONDITIONAL",
            bar_increment=BAR_INCREMENT,
        )

    def export_bundle(self, out_dir: str | Path) -> Path:
        est_dicts = {k: v.to_dict() for k, v in self.results.items()}

        # MR-428: Registered primary HypothesisFamily only (sensitivity methods do not enter primary family)
        family = HypothesisFamily(
            family_id=self.plan.multiplicity_family_id,
            estimand_ids=(self.plan.estimand_id,),
            primary_methods=self.plan.primary_methods,
            adjustment_method=self.plan.multiplicity_method,
        )
        primary_obs_p: list[float] = []
        primary_ids: list[str] = []
        for pm in self.plan.primary_methods:
            res = self.results.get(pm)
            if res is not None and res.p_value.is_observed:
                primary_obs_p.append(res.p_value.unwrap())
                primary_ids.append(f"{self.plan.estimand_id}:{pm}")
        mult = (
            adjust_multiplicity(
                primary_obs_p,
                family_id=family.family_id,
                method=family.adjustment_method,
                hypothesis_ids=tuple(primary_ids),
                registered_family_size=len(self.plan.primary_methods),
            ).to_dict()
            if primary_obs_p
            else {
                "family_id": family.family_id,
                "method": family.adjustment_method,
                "n_hypotheses": len(self.plan.primary_methods),
                "n_missing_tests": len(self.plan.primary_methods),
                "adjusted_p_values": [],
            }
        )
        mult["registered_family"] = family.to_dict()

        # MR-426: Method-indexed assumption ledger
        assumptions = self.assumption_registry.to_dict()
        ident_dict = self.identification.to_dict() if self.identification else {}
        sens_dict = {
            "anderson_rubin": self.weak_result.to_dict() if self.weak_result else None,
            "pleiotropy_frontier": self.sensitivity_frontier.to_dict() if self.sensitivity_frontier else None,
            "observational_equivalence": self.equivalence.to_dict() if self.equivalence else None,
            "overlap_sensitivity": self.overlap_sensitivity,
        }
        closure = self.build_closure_ledger()
        strobe = build_strobe_mr_checklist(
            has_estimand=True,
            has_harmonization=self.harmonized is not None,
            has_identification=self.identification is not None,
            has_estimators=len(self.results) > 0,
            has_sensitivity=self.sensitivity_frontier is not None,
            has_overlap_verified=bool(
                self.covariance and self.covariance.origin == CovarianceOrigin.VERIFIED_INDEPENDENCE
            ),
        )
        report_html = render_scientific_companion(
            study_id=self.manifest.study_id,
            estimand=self.manifest.estimand.to_dict(),
            identification=ident_dict,
            estimator_results=est_dicts,
            assumptions=assumptions,
            sensitivity=sens_dict,
            strobe=strobe,
            gamma=self.harmonized.gamma if self.harmonized else None,
            Gamma=self.harmonized.Gamma if self.harmonized else None,
            closure_ledger=closure.to_dict(),
            evidence_graph=self.evidence_ledger.summary(),
            covariance=self.covariance.to_dict() if self.covariance else {},
            execution_plan=self.plan.to_dict(),
        )

        payloads: dict[str, Any] = {
            "manifest.frozen.json": self.manifest.to_dict(),
            "execution_plan.json": self.plan.to_dict(),
            "input_certificates.json": {k: v.to_dict() for k, v in self.input_certificates.items()},
            "harmonization.json": self.harmonized.to_dict() if self.harmonized else {},
            "selection_history.json": self.selection_history.to_dict() if self.selection_history else {},
            "instrument_summary.json": next(iter(self.results.values())).instrument_strength if self.results else {},
            "sample_overlap.json": self.overlap_graph.to_dict(),
            "covariance.json": self.covariance.to_dict() if self.covariance else {},
            "identification.json": ident_dict,
            "assumptions.json": assumptions,
            "estimands.json": self.manifest.estimand.to_dict(),
            "estimator_results.json": est_dicts,
            "confidence_sets.json": {k: v.confidence_set.to_dict() for k, v in self.results.items()},
            "sensitivity.json": sens_dict,
            "multiplicity.json": mult,
            "evidence_graph.json": self.evidence_ledger.summary(),
            "execution_witnesses.json": [w.to_dict() for w in self.execution_witnesses],
            "reference_validation.json": {"status": "NOT_RUN", "mode": "standalone"},
            "unresolved_obligations.json": [o.to_dict() for o in closure.obligations],
            "closure_ledger.json": closure.to_dict(),
            "claims.json": {
                "bar_increment": BAR_INCREMENT,
                "study_mode": self.plan.study_mode,
                "colocalization_proves_mediation": False,
                "experimental_promoted": False,
                "identification_status": ident_dict.get("status", "unknown"),
                "covariance_origin": self.covariance.origin.value if self.covariance else "unknown",
            },
            "strobe_mr.json": strobe,
        }
        return write_study_bundle(out_dir, payloads, report_html, enter_mr_version="1.0.0")
