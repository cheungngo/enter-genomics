# Changelog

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
- Added `src/enter_genomics/discriminate/algos_a.py` implementing corrected v1.1 solvers: `fibre_minimax_assessment` (`Enter-FibreMinimax`: boundary singleton uniqueness + exact equality $\mathcal{M} = \Phi$ + `row_space_noise_scale`), `ReuseBudgetLedger` (`Enter-ReuseBudget`: `CONDITIONALLY_GAUSSIAN` + safe terminal allocation), `assess_chrono_dag` (`Enter-ChronoDAG`: global vs triplewise PSD & linear-correlation-only semantics), and `multiwidth_cancellation` / `multiwidth_spectral_gap` / `multiwidth_convex_hull_dual` (`Enter-MultiWidth` A/B/C).
- Added `src/enter_genomics/discriminate/diagnostics.py` covering `DISC-R1` through `DISC-R10` and `enter-genomics discriminate {inspect,verify,errata}` CLI subcommands.

### ENTER-EVIDENCE (`EV-R1`–`EV-R12`), ENTER-VERIFY & ENTER-LINEAGE
- Added `src/enter_genomics/contracts/evidence_integrity.py`, `src/enter_genomics/evidence/integrity.py`, `src/enter_genomics/governance/errata.py` (`ERR-001..010`, `EG-ALG-05` permanent withdrawal, `Host-C-*` documentary-only rule, structural single-scalar insufficiency check), and `tools/research/manuscript_identity.py`.
- Upgraded offline Scientific Companion (`src/enter_genomics/companion/companion.py`) with automatic `EG-718` proposal banners, unknown-dependence counts, and abstention reporting.
- Registered `registries/research/{discriminate,evidence,lineage}/` and added `docs/research/{discriminate,evidence}/index.md` plus full test suites under `tests/{governance,evidence,discriminate}/`.

## Unreleased — ENTER-SHIELD Initiative Integration (2026-12-17)
- Added explicit empirical vs synthetic execution dispatch (`src/enter_genomics/workflow/dispatch.py`), task-oriented multi-method workflow plans, separated dataset configuration vs content digests, and semantic registry validation.
- Added 9th experimental workspace package `packages/enter-prs` (`enter-prs` v0.1.0, `ENG-PRS`) for `SHIELD-R3` (Pullback-XPASS).
- Implemented ENTER-SHIELD contracts (`src/enter_genomics/contracts/shield/`), experimental namespaces across `enter-core` (`edgegate`, `spectral_cert`), `enter-ldsc` (`spectator_lava`), `enter-magma` (`network`, `cutcert_plexus`), and `enter-fmap` (`transfer.py`).
- Registered `registries/research/initiatives.toml` and `registries/research/shield/*.toml` (8 programs, 22 manuscripts, 48 obligations, 36 invariants), `formal/enter-resolution/verification/shield-statements.json` (20 candidate statements), `studies/shield_abstract/`, and `enter-genomics shield` CLI commands.

## [0.1.0] - 2026-12-17
### Added
- Consolidated all seven ENTER repositories (`enter-core 2.1.0`, `enter-ldsc 3.0.0`, `enter-magma 3.0.0`, `enter-twas 3.1.0`, `enter-coloc 3.1.0`, `enter-mr 1.0.0`, `cgr-enter 8.1.0`) into the `enter-genomics` Option-C/Option-B hybrid monorepo.
- Generated Phase 0 immutable migration baselines and SHA-256 source manifests in `migration/baseline/`.
- Implemented ENTER-SIS 3.0 core contracts (`Lifted`/`MissingWitness`, `ScientificResultV3`, `CanonicalVariant`, `VariantUniverse`, `MatrixCertificate`, typed cross-engine exchanges).
- Implemented unified Study Manifest v1, DAG workflow executor, deterministic named RNG streams, content-addressed cache keys, and EG-030 reproducibility bundles with SHA-256 checksums and numerical replay.
- Implemented seven coordinated ledgers (L1–L7), 12 independent evidence axes, 14-category contradiction engine, evidence-backed Platform Gates A–P, ADR-005 experimental quarantine, offline 24-section Scientific Companion, unified `enter-genomics` CLI, and 30 platform metamorphic tests (`EG-MT-001`–`EG-MT-030`).
