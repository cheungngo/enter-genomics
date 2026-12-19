# Changelog

## [0.4.0 — ENTER-DOCS 2.0 Documentation Upgrade] - 2026-12-19

### Documentation & Validation Integration (`BAR_INCREMENT = 0`, ADR-005 preserved)
- Reconciled root `README.md` into a 16-section validation-aware scientific entry point with a live Validation Status Dashboard, evidence-aware badges, accurate 11-package workspace inventory, and 24-command CLI summary.
- Added `validation.lock.toml`, `docs/development/documentation-audit.md`, `docs/scientific-status.md`, `docs/evidence-summary.md`, `docs/architecture/validation-integration.md`, `docs/science/identification.md`, `docs/validation/revision-compatibility.md`, `docs/validation/unresolved-obligations.md`, `docs/benchmarks/benchmark-taxonomy.md`, `docs/research/validation-readiness.md`, `docs/reproducibility/validation-provenance.md`, and `docs/releases/0.4.0/{validation-status,evidence-compatibility}.md`.
- Added `docs/evidence/` portal (`capability-evidence-matrix.md`, `claim-evidence-matrix.md`, `negative-results.md`), machine-readable catalogs (`docs/catalog/capability-evidence.json`, `docs/catalog/validation-snapshot.json`), and JSON Schemas under `schemas/validation/`.
- Completed standardized Scientific Evidence Cards across all 11 engine guides (`docs/engines/*`, including new `enter-fmap.md` and `enter-prs.md`), added validation engine cards for `enter-cell` and `enter-spatial`, and added standardized ENTER-VALIDATE & interpretation-boundary sections to all 11 `packages/*/README.md` files.
- Upgraded `AGENTS.md`, `llms.txt`, `llms-full.txt`, LLM Context Packs (`G`–`L`), validation-aware `retrieval-index.jsonl`, and CI checker `tools/documentation/check_validation_docs_v2.py` (`DOC-VAL-001`–`DOC-VAL-020`).

## [Unreleased] — EG-VALDOC Scientific Validation Documentation Integration

### Added
- **External Validation Documentation Domain (`docs/validation/`)**: Added 75 structured documentation files covering the ENTER-VALIDATE 2.0 programme (pinned at `4d9f5b2ef2`), non-collapsed `V1`–`V5` dimensions, `VAL-01`–`VAL-16` gates, `E0`–`E5` evidence hierarchy, `C0`–`C5` comparator maturity, `G0`–`G4` governance classes with all 36 `GOV-001`–`GOV-036` challenges indexed, 20 preregistered study pages (`EV-101`–`EV-404`), 10 engine validation cards, 7 crosswalks (including Study `083DvA`–`083DvD` motivating obligations), and the preserved historical `0.1.0` pilot report (`PGS005000`).
- **Machine-Readable Validation Catalogs & Registries**: Added `registries/external_validation/{sources.toml,crosswalks.toml,snapshots.lock.json}`, `schemas/external_validation/{snapshot,validation_catalog}.schema.json`, and 6 generated catalogs under `docs/catalog/validation*.json`.
- **Offline Verification Tooling, CI & 40 Regression Tests**: Added `tools/validation_docs/` (8 deterministic offline tools with `python -O`-safe guards enforcing `VALDOC-INV-001`–`VALDOC-INV-020`), `.github/workflows/validation-documentation.yml`, and `tests/validation_docs/` (`VD-001`–`VD-040`).

### Changed
- Updated `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CITATION.cff`, `llms.txt`, `docs/index.md`, `docs/implementation-status.md`, `docs/known-limitations.md`, `docs/architecture/*`, `docs/governance/*`, `docs/engines/index.md`, `docs/llm/*`, `docs/catalog/capabilities.json`, and individual engine READMEs to surface scoped external validation evidence while preserving `BAR_INCREMENT = 0`.

## [0.4.0] - 2026-12-18 (ENTER-SIS 4.0)

### Added
- **Execution Truth & Governance**: `MethodExecutionCertificate`, `verify_gate_evidence_artifact`, check-derived canonical Seven-Ledger statuses (zero hardcoded `PASS`), formal C0–C8 `ClaimCompiler` (`compile_claim`, `audit_handoff_payload`), and `CrossStudyHandoff` with canonical `BiologicalAxis` IDs.
- **Empirical Infrastructure & Independence**: `EvidenceIndependenceGraph`, `PhenotypeCompatibilityContract`, `AlleleFrequencyRecord` (`MAF != EAF`), accession-driven `acquisition.py` state machine with HTML-masquerade guard and `GSE220442` GEO resolver, and centralized `registries/datasets/` TOML catalogs.
- **Statistical Genetics & Resolution**: `enter_twas.reconciliation` (Cauchy–Schwarz multi-SNP attainable bounds), `algorithms.cross_ancestry` (deterministic variant ordering, signed LD $R_{\text{aligned}} = D R D$, correlated composite Stouffer), `algorithms.molecular_resolution` (`MolecularResolutionSet`, SVD $\kappa(B_X)$), and `enter_mr.identification` (`MRIdentificationCertificate`, LD-aware AR test, Drug-Target Proxy Ontology, `MediationCompatibilityCertificate`).
- **New Workspace Engines**: `packages/enter-cell` (`enter_cell` `0.1.0`: genuine `CR2` vs `CR1S`, paired donor contrasts, `GeneUniverseCertificate`, locus leave-out) and `packages/enter-spatial` (`enter_spatial` `0.1.0`: `SpatialCoverageCertificate`, `FEATURE_NOT_IN_PANEL`, layer-restricted spatial nulls with $P_{\min}=1/(B+1)$, `NeuropathologyBridge`).
- **Observation Governance, Companion 2.0 & Study 083**: `ObservationCertificate`, `AncestryTransferCertificate`, `NextEvidencePlanner` + quarantined `ENTER-ESA`/`ENTER-ILA`, `ScientificCompanionV2` with hard study filters and problem register, and declarative `studies/083_longevity/` benchmark manifests.

### Changed
- Synchronized authoritative platform version (`0.4.0`), `ENTER-SIS 4.0`, and all 11 workspace engine registrations across `version.py`, `pyproject.toml`, `compatibility.toml`, `registries/packages.toml`, `CITATION.cff`, `AGENTS.md`, `README.md`, and `docs/catalog/`.


## [0.3.0] - 2026-12-18 — ENTER-SIS 3.1 Scientific Integrity, ENTER-Data, Multimodal Extensions & 103E 25-Scenario Benchmark
### Priority 0 Scientific Integrity & Governance (`PLAN-001`–`PLAN-011`)
- **Incompatible Molecular Types (`contracts/molecular.py`)**: Separated `MarginalQTL` from `MolecularPredictionWeight`; `require_marginal_qtl_for_mr_or_coloc()` blocks MASHR weights and fabricated standard errors from MR and colocalization under both normal Python and `python -O`.
- **Permanent Runtime Guards (`contracts/guards.py`)**: Added `ScientificInvariantError`, `require_disjoint`, `require_bar_increment_zero`, `require_finite_observed`, and `require_complete_panel` with zero `assert` dependence.
- **Extended Missingness & Contradictions (`contracts/missingness.py`, `evidence/contradictions.py`)**: Added 19 study-derived `MissingReason` codes, `MissingDataPolicy`, and 16 study-derived `ContradictionCategory` values.
- **Lineage & Independent Replication (`contracts/lineage.py`)**: Added `DatasetLineage`, `OverlapClassification`, and `account_independent_replications()` ensuring high `PP.H4` and `UNKNOWN_OVERLAP` never inflate independent replication counts.
- **Validation & Execution Witnesses (`contracts/validation_witness.py`)**: Enforced `ValidationWitness` tolerance verification before `ValidationState.REFERENCE_COMPARED`, and `MethodExecutionWitness` fallback transparency (`PLAN-009` / `PLAN-010`).
- **Fail-Closed Direction & Explainable Promotion (`workflow/engine.py`, `governance/policy.py`, `governance/hypothesis_policy.py`)**: Changed `_infer_evidence_direction()` fallthrough default from `SUPPORTS` to `INCONCLUSIVE`, added `PromotionDecision` + `evaluate_promotion()`, and added declarative `HypothesisPolicy` + `evaluate_compound_claim()`.
- **Claim Linter (`governance/linter.py`)**: Added all 10 restricted reporting phrases with recommended conservative alternatives.

### Empirical Data, Kernels, Design, Validation & Experimental Extensions (`PLAN-012`–`PLAN-035`)
- **ENTER-Data (`src/enter_genomics/data/`)**: Added `DatasetDescriptor`, `RunOutcome`, content-addressed SHA-256 cache keys (`compute_cache_key`), gzip EOF verification, GWAS autosomal/chrX certificates, and honest project User-Agent.
- **Centralized Kernels & Certificates (`src/enter_genomics/diagnostics/kernels.py`)**: Added numerically stable `acat_combine`, true covariance-aware `correlated_stouffer_z`, registered `partial_correlation` methods, MR `InstrumentSelectionPolicy` / `InstrumentStrengthReport`, `DenseLocusCertificate`, `MethodIdentityKind`, and `MagmaBinaryDescriptor`.
- **Longitudinal Design & Predictive Validation (`design/longitudinal.py`, `validation/predictive.py`)**: Added `StudyDesignKind`, `paired_difference_ancova`, `separate_within_vs_between_arm`, `SubjectAwareEvaluationReport`, formal one-sided `noninferiority_test`, `roc_auc_with_degeneracy_flags`, and `audit_feature_leakage`.
- **Internal Experimental Multimodal Extensions (`src/enter_genomics/extensions/`)**: Added `transcriptomics`, `cellular_spatial` (donor pseudobulk + `O(kN)` sparse CSR graphs + 3-sensitivity spatial gate), `epigenomics`, and `pharmacovigilance`.
- **Study 103E Benchmark, CLI & CI**: Added 7 manifests (`studies/103e/{A..G}/study.json`), 25-scenario catalogue (`benchmarks/studies/103e/regression_catalogue.json`), `tests/benchmarks/test_103e_25_scenarios.py`, `Study.from_manifest`, `enter-genomics data verify`, `enter-genomics doctor --strict`, and tiered `.github/workflows/` CI files.

## [0.2.0] - 2026-12-18 — Platform Integrity (EG-901–912), Phase A/B Contracts (EG-801–824) & Revision 1 Algorithms (EG-ALG-09B–21)
### P0 Platform Integrity & Evidence-Accounting Repairs (`EG-901`–`EG-912`)
- **Observation vs Support (`EG-901`)**: Added `ObservationStatus`, `EvidenceDirection`, `ValidationStatus`, and `EvidenceAxisDecision` in `src/enter_genomics/contracts/evidence_decision.py`; updated `_axis_state_for_engine()` and `a3_genetic_association` in `workflow/engine.py` so observed null, inconclusive, or invalid results never become `SUPPORTED_WITHIN_MODEL`.
- **Deduplication vs Verified Independence (`EG-902`, `EG-909`, `EG-910`)**: Upgraded `EvidenceGraph.count_independent_primary_datasets()` in `src/enter_genomics/evidence/graph.py` to report separate counts (`declared_dataset_count`, `distinct_content_count`, `known_overlap_cluster_count`, `verified_replication_count`, `replication_status`, and `EG-ALG-10B` certified clique capacity `[L, U]`), computed `invariant_holds` dynamically, added `allow_overwrite=False` duplicate-ID rejection (`EG-909`), and added `verify_referential_integrity()` (`EG-910`).
- **Lossless Multi-Result Aggregation & Typed Digests (`EG-903`, `EG-904`)**: Preserved all task results per engine under `engines/<eng>/results.json` (while retaining legacy `result.json`), separated `file_content_digest` from `configuration_digest` via `TypedArtifactDigest` and `DigestScope`, and prevented configuration hashes from substituting for file-content identity.
- **Exhaustive Claim Ceilings & Experimental Inheritance (`EG-905`, `EG-912`)**: Added `src/enter_genomics/evidence/claim_policy.py` with exhaustive `EXHAUSTIVE_IDENTIFICATION_CEILINGS` (rejecting unknown states rather than falling back to `MODEL_CONDITIONAL`) and end-to-end `experimental=True` ceiling enforcement.
- **Empirical Execution Contracts & Method Identity (`EG-906`, `EG-911`, `EG-817`)**: Added `EngineExecutionRequest` and `ResourcePolicy` in `src/enter_genomics/contracts/execution.py`; upgraded `workflow/dispatch.py` to pass versioned requests and raise `MethodIdentityMismatchError` on silent method substitution.
- **Workspace-Wide Test Inventory & CI (`EG-907`)**: Added `tools/testing/run_workspace_tests.py`, `enter-genomics workspace {inspect,test}`, and `.github/workflows/workspace-tests.yml` (Python 3.11/3.12 + `python -O` + documentation drift).

### Phase A/B Identification & Governance Contracts (`EG-801`–`EG-806`, `EG-821`, `EG-824`, `ALG-R4`)
- **Competing-Explanation Consensus Engine (`EG-801`)**: Implemented `CompetingExplanation`, `ConsensusDecision`, and order-invariant `adjudicate_competing_explanations()` in `src/enter_genomics/evidence/competing_explanations.py` integrated with `EG-ALG-09B`.
- **MR Open-Conditions Checklist (`EG-802`)**: Added `MROpenConditionsChecklist` and `ConditionStatus` in `src/enter_genomics/contracts/identification_conditions.py`.
- **Annotation Supply-vs-Selection Certificate (`EG-803`)**: Added `AnnotationSupplyCertificate` and `AnnotationOrigin` in `src/enter_genomics/contracts/annotation_supply.py`.
- **Extended Observation, Abstention & L7 Simultaneous Uncertainty (`EG-804`, `EG-805`, `EG-806`, `ALG-R4-06`)**: Added `ExtendedObservationState`, `FibreAbstentionReason`, `FinalDecision`, `ReportingStatusLabel`, and `SimultaneousUncertaintyRecord` in `src/enter_genomics/contracts/uncertainty.py`.
- **Formal Verification Quarantine & Production Method Guard (`EG-821`, `EG-824`, `ALG-R4-04`)**: Added `FormalVerificationStatus`, `FormalArtifactRecord`, `compute_effective_verification_tiers`, and `PRODUCTION_METHOD_ALLOWLIST` in `src/enter_genomics/governance/formal_guard.py`, plus `enter-genomics formal status`.

### Fourteen Quarantined New Algorithmic Results (`EG-ALG-09B`–`EG-ALG-21`, ADR-005)
- Added `src/enter_genomics/algorithms/` implementing all 14 Revision 1 computational extensions (`ENTER-RCONSENSUS`, `ENTER-REPCAP`, `ENTER-REFBREAK`, `ENTER-TRES`, `ENTER-NRES`, `ENTER-ASSUMPTION-GAP`, `ENTER-MINCONFLICT`, `ENTER-MINREFINE`, `ENTER-CLAIM-MEET`, `ENTER-EXCLUSION-CERT`, `ENTER-DEPENDENCE-LP`, `ENTER-JOINTSET`, `ENTER-METRIC-RESOLVE`, `ENTER-URC`), all quarantined under ADR-005 (`experimental=True`, `BAR_INCREMENT=0`), exposed via `enter-genomics algorithms {list,status}`, and verified against every worked synthetic example in `tests/algorithms/test_new_algorithmic_results_r1.py`.
- Added machine-readable upgrade lifecycle registry `registries/upgrades/upgrade_registry.toml`, new documentation pages (`docs/research/algorithms/index.md`, `docs/architecture/integrity-and-resolution.md`), and regenerated all `docs/catalog/` metadata and `llms*.txt` artifacts.

## Unreleased — ENTER-DISCRIMINATE, ENTER-EVIDENCE, ENTER-VERIFY & ENTER-LINEAGE Upgrade (2026-12-17)
### Platform Correctness & Governance (P0)
- **Exact Set-Membership Gates & Profile-Aware Gate P (`src/enter_genomics/governance/membership.py`, `gates.py`)**: Separated `MIGRATION_PACKAGES` (7 original migrated packages), `WORKSPACE_PACKAGES` (9 declared workspace packages from `compatibility.toml`), and `LEGACY_NAMESPACES`; replaced integer count checks (`== 7`) with exact set-membership equality via `ComponentGateInventory`; strengthened Gate P to require `status == PASSED`, `executed == True`, and `evidence_verified == True`, rejecting unwitnessed `NOT_APPLICABLE`.
- **Workflow Abstention & Provenance (`src/enter_genomics/workflow/abstention.py`, `engine.py`)**: Added typed `AbstentionRecord` (`ENTER-ABSTAIN` / `EG-704`) and `ComputationAttempt`, task-specific `input_artifact_ids` tracking, result-derived `EvidenceAxes` support, and per-result claim ceilings in Ledger L6.
- **Five Immediate Source Fixes**:
  - Scale-invariant linear target estimability ($\rho_c = \|P_{\ker A} c\|_2 / \|c\|_2$, $\kappa_c + \rho_c^2 = 1$, `ZERO_TARGET`, `NUMERICAL_RANK_UNRESOLVED`) in `packages/enter-core/src/enter_core/observation/geometry.py`.
  - Matrix inertia $(n_+, n_-, n_0)$ separated from full numerical rank ($n_+ + n_-$) in `packages/enter-fmap/src/enter_fmap/diagnostics/numerical.py`.
  - Structured `ObservationRefinementWitness` replacing symbolic fallback strings in `packages/enter-fmap/src/enter_fmap/resolution/refinement.py`.
  - Explicit `DependenceStatus` (`UNKNOWN_DEPENDENCE` vs `VERIFIED_INDEPENDENT`) in `src/enter_genomics/evidence/graph.py`.
  - Parent `MatrixCertificate` verification, bijection permutation enforcement, and explicit `subset_ld_and_effects` in `src/enter_genomics/contracts/variants.py`.
- Fixed word-boundary regex escapes in `src/enter_genomics/governance/linter.py`.

### ENTER-DISCRIMINATE (`DISC-R1`–`DISC-R14`) & `Enter-Genomics-Algos-A` v1.1
- Added `src/enter_genomics/discriminate/algos_a.py` implementing corrected v1.1 solvers: `fibre_minimax_assessment` (`Enter-FibreMinimax`), `ReuseBudgetLedger` (`Enter-ReuseBudget`), `assess_chrono_dag` (`Enter-ChronoDAG`), and `multiwidth_cancellation` / `multiwidth_spectral_gap` / `multiwidth_convex_hull_dual` (`Enter-MultiWidth` A/B/C).
- Added `src/enter_genomics/discriminate/diagnostics.py` covering `DISC-R1` through `DISC-R10` and `enter-genomics discriminate {inspect,verify,errata}` CLI subcommands.

### ENTER-EVIDENCE (`EV-R1`–`EV-R12`), ENTER-VERIFY & ENTER-LINEAGE
- Added `src/enter_genomics/contracts/evidence_integrity.py`, `src/enter_genomics/evidence/integrity.py`, `src/enter_genomics/governance/errata.py` (`ERR-001..010`, `EG-ALG-05` permanent withdrawal, `Host-C-*` documentary-only rule), and `tools/research/manuscript_identity.py`.
- Upgraded offline Scientific Companion (`src/enter_genomics/companion/companion.py`) with automatic `EG-718` proposal banners, unknown-dependence counts, and abstention reporting.

## Unreleased — ENTER-SHIELD Initiative Integration (2026-12-17)
- Added explicit empirical vs synthetic execution dispatch (`src/enter_genomics/workflow/dispatch.py`), task-oriented multi-method workflow plans, separated dataset configuration vs content digests, and semantic registry validation.
- Added 9th experimental workspace package `packages/enter-prs` (`enter-prs` v0.1.0, `ENG-PRS`) for `SHIELD-R3` (Pullback-XPASS).
- Implemented ENTER-SHIELD contracts (`src/enter_genomics/contracts/shield/`), experimental namespaces across `enter-core`, `enter-ldsc`, `enter-magma`, and `enter-fmap`, and `enter-genomics shield` CLI commands.

## [0.1.0] - 2026-12-17
### Added
- Consolidated all seven ENTER repositories (`enter-core 2.1.0`, `enter-ldsc 3.0.0`, `enter-magma 3.0.0`, `enter-twas 3.1.0`, `enter-coloc 3.1.0`, `enter-mr 1.0.0`, `cgr-enter 8.1.0`) into the `enter-genomics` Option-C/Option-B hybrid monorepo.
- Generated Phase 0 immutable migration baselines and SHA-256 source manifests in `migration/baseline/`.
- Implemented ENTER-SIS 3.0 core contracts, unified Study Manifest v1, DAG workflow executor, deterministic named RNG streams, EG-030 reproducibility bundles, seven coordinated ledgers (L1–L7), 12 independent evidence axes, 14-category contradiction engine, Platform Gates A–P, ADR-005 quarantine, offline 24-section Scientific Companion, unified `enter-genomics` CLI, and 30 platform metamorphic tests (`EG-MT-001`–`EG-MT-030`).
