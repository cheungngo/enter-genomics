---
document_id: DOC-ARCH-INT-001
title: Platform Integrity, Identification Contracts, and Upgrade Governance (v0.2.0)
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - integrity
  - competing-explanations
  - mr-checklist
  - formal-quarantine
  - workspace-tests
related_documents:
  - docs/implementation-status.md
  - docs/research/algorithms/index.md
---
# Platform Integrity, Identification Contracts, and Upgrade Governance (`v0.2.0`)

Version `0.2.0` implements the P0 scientific-correctness repairs (`EG-901`–`EG-912`), core Phase A/B identification contracts (`EG-801`–`EG-806`, `EG-821`, `EG-824`), and machine-readable upgrade lifecycle tracking (`registries/upgrades/upgrade_registry.toml`) while keeping `BAR_INCREMENT = 0` and preserving all nine workspace packages and seven legacy namespaces.

## P0 integrity repairs (`EG-901`–`EG-912`)

- **Observation is not support (`EG-901`):** `src/enter_genomics/contracts/evidence_decision.py` separates `ObservationStatus`, `EvidenceDirection` (`SUPPORTS`, `CONTRADICTS`, `INCONCLUSIVE`, `NOT_ASSESSED`), and `ValidationStatus`. Observed null, inconclusive, or invalid results never produce `SUPPORTED_WITHIN_MODEL`.
- **Deduplication is not verified independence (`EG-902`):** `src/enter_genomics/evidence/graph.py` separately reports `declared_dataset_count`, `distinct_content_count`, `known_overlap_cluster_count`, `verified_independent_pairs`, `unknown_dependence_pairs`, `verified_replication_count`, `replication_status`, and certified clique capacity bounds `[L, U]` (`EG-ALG-10B`).
- **Lossless multi-result aggregation (`EG-903`):** `src/enter_genomics/workflow/engine.py` preserves every task result under `tasks/<task_id>/result.json` and lossless engine indices `engines/<engine>/results.json` rather than overwriting earlier tasks from the same engine.
- **Typed content vs configuration digests (`EG-904`):** `TypedArtifactDigest` and `DigestScope` prevent configuration hashes from substituting for verified file-content identity (`file_content_digest = null`, `content_verified = false` when no file is hashed).
- **Exhaustive claim-ceiling policy (`EG-905` / `EG-912`):** `src/enter_genomics/evidence/claim_policy.py` maps every `IdentificationState` exhaustively without permissive fallbacks and propagates `experimental = True` into `EXPERIMENTAL_INTERPRETATION_ONLY`.
- **Versioned empirical request & method identity (`EG-906` / `EG-911`):** `EngineExecutionRequest` and `dispatch_engine_task` pass explicit study/task/method/artifact/digest contracts to empirical runners and raise `MethodIdentityMismatchError` on silent method substitution.
- **Duplicate ID rejection & referential integrity (`EG-909` / `EG-910`):** `EvidenceGraph.add_node(..., allow_overwrite=False)` rejects duplicate scientific node IDs, and `verify_referential_integrity()` flags dangling edges and contradictory independence/overlap declarations.
- **Workspace-wide test discovery (`EG-907`):** `tools/testing/run_workspace_tests.py` and `enter-genomics workspace {inspect,test}` discover and report `tests/` plus all nine `packages/*/tests/` suites alongside `.github/workflows/workspace-tests.yml`.

## Phase A/B identification and quarantine contracts

- **`EG-801` (`ENTER-EXPLAIN`):** `src/enter_genomics/evidence/competing_explanations.py` implements order-invariant set-valued competing-explanation adjudication integrated with `EG-ALG-09B` source-disruption budgets.
- **`EG-802` (`MROpenConditionsChecklist`):** `src/enter_genomics/contracts/identification_conditions.py` tracks all 12 MR identification conditions with explicit `OPEN`/`ASSUMED`/`CONTRADICTED` statuses.
- **`EG-803` (`AnnotationSupplyCertificate`):** `src/enter_genomics/contracts/annotation_supply.py` separates externally supplied annotations from discovery/validation-selected annotations and flags circularity.
- **`EG-804` / `EG-805` / `EG-806` / `ALG-R4-06`:** `src/enter_genomics/contracts/uncertainty.py` provides extended observation states (`EMPTY_WINDOW`, `MODEL_UNAVAILABLE`, `DEADLINE_EXCEEDED`), multi-label abstention reasons, L7 simultaneous uncertainty records rejecting unverified `SUPPORT`, and reporting status labels.
- **`EG-821` / `EG-824` / `ALG-R4-04`:** `src/enter_genomics/governance/formal_guard.py` separates formal source presence from kernel-replayed proofs, computes dependency-monotone effective verification tiers, and blocks quarantined research notes (e.g., `cosine-ldsc`) from default production dispatch.

## Identification validation obligations

Statistical identification (`V3`) is evaluated independently of computational correctness (`V1`) in [Validation Dimensions](../validation/validation-dimensions.md), with motivating obligations from Studies `083DvA`–`083DvD` documented in [Study 083 Validation Lessons](../validation/crosswalks/study-083-lessons.md).
