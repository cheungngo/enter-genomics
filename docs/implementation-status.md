---
document_id: DOC-STATUS-001
title: Implementation Status Matrix
document_type: status
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.2"
source_revision: null
keywords:
  - status
  - maturity
  - capabilities
  - verification
related_documents:
  - docs/catalog/capabilities.json
  - docs/known-limitations.md
  - docs/research/algorithms/index.md
  - docs/architecture/integrity-and-resolution.md
---
# Implementation Status

Software implementation, automated testing, and scientific validation are tracked independently. Machine-readable equivalents: `docs/catalog/capabilities.json` and `registries/upgrades/upgrade_registry.toml`.

## Status definitions

`PLANNED`, `STUB`, `PARTIAL`, `IMPLEMENTED`, `TESTED`, `EXPERIMENTAL`, `DEPRECATED`, `UNAVAILABLE`, `UNKNOWN`.

## Platform capability matrix (`v0.4.0`)

| ID | Capability | Implementation | Test status | Scientific validation |
|---|---|---|---|---|
| `CAP-PLATFORM-001` | Unified `enter_genomics` namespace & lazy facades | `IMPLEMENTED` | `TESTED` | N/A |
| `CAP-PLATFORM-002` | Nine-package workspace preserving 7 legacy namespaces | `IMPLEMENTED` | `TESTED` | N/A |
| `CAP-PLATFORM-003` | Synthetic end-to-end study (`ENTER-DEMO-001`) | `IMPLEMENTED` | `TESTED` | Not empirical (`synthetic_validation`) |
| `CAP-PLATFORM-004` | Study Manifest v1 validator & frozen plan compiler | `IMPLEMENTED` | `TESTED` | N/A |
| `CAP-PLATFORM-005` | Seven-ledger suite (`L1`–`L7`), exact-membership Gates A–P & profile-aware Gate P | `IMPLEMENTED` | `TESTED` | Requires review |
| `CAP-PLATFORM-006` | Offline 24-section Scientific Companion (`grounded`/`develop`/`plain` + `EG-718` banner) | `IMPLEMENTED` | `TESTED` | N/A |
| `CAP-PLATFORM-007` | Study 103E benchmark asset discovery (`benchmarks/studies/103e/`) | `PARTIAL` | `TESTED` | `UNKNOWN` |
| `CAP-PLATFORM-008` | Empirical multi-engine orchestration on external cohorts | `PARTIAL` | `UNKNOWN` | `UNKNOWN` (fails closed without real data) |
| `CAP-PLATFORM-009` | Typed computational abstention (`ENTER-ABSTAIN` / `EG-704`) & exhaustive per-result claim ceilings (`EG-905`) | `IMPLEMENTED` | `TESTED` | N/A (execution integrity) |
| `CAP-PLATFORM-010` | P0 integrity repairs (`EG-901`–`EG-912`): observation != support, separated independence accounting, lossless engine results, typed digests, versioned empirical requests, workspace test inventory | `IMPLEMENTED` | `TESTED` | N/A (governance & execution integrity) |
| `CAP-PLATFORM-011` | Phase A/B identification & quarantine contracts (`EG-801`–`EG-806`, `EG-821`, `EG-824`): competing explanations, MR checklist, annotation supply certificate, L7 simultaneous uncertainty, formal guard | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` (empirical validation pending) |

## New Algorithmic Results (Revision 1: `EG-ALG-09B`–`EG-ALG-21`, ADR-005 Quarantined)

| Capability | Implementation status | Test status | Scientific validation |
|---|---|---|---|
| `EG-ALG-09B` (`ENTER-RCONSENSUS`), `EG-ALG-10B` (`ENTER-REPCAP`), `EG-ALG-16B` (`ENTER-CLAIM-MEET`), `EG-ALG-17` (`ENTER-EXCLUSION-CERT`), `EG-ALG-18` (`ENTER-DEPENDENCE-LP`), `EG-ALG-19` (`ENTER-JOINTSET`) | `EXPERIMENTAL` | `TESTED` (worked synthetic examples) | `NOT_EVALUATED` (ADR-005 quarantined, `BAR_INCREMENT = 0`) |
| `EG-ALG-11B` (`ENTER-REFBREAK`), `EG-ALG-12B` (`ENTER-TRES`), `EG-ALG-12C` (`ENTER-NRES`), `EG-ALG-15B` (`ENTER-MINREFINE`), `EG-ALG-20` (`ENTER-METRIC-RESOLVE`), `EG-ALG-21` (`ENTER-URC`) | `EXPERIMENTAL` | `TESTED` (worked synthetic examples) | `NOT_EVALUATED` (ADR-005 quarantined, `BAR_INCREMENT = 0`) |
| `EG-ALG-13B` (`ENTER-ASSUMPTION-GAP`) & `EG-ALG-14B` (`ENTER-MINCONFLICT`) | `EXPERIMENTAL` | `TESTED` (worked synthetic examples) | `NOT_EVALUATED` (ADR-005 quarantined, `BAR_INCREMENT = 0`) |

## ENTER-SHIELD Research Infrastructure (`SHIELD-R1`–`SHIELD-R8` & `enter-prs` v0.1.0)

| Capability | Implementation status | Test status | Scientific validation |
|---|---|---|---|
| Empirical-vs-synthetic dispatch refusal & task-oriented workflow | `IMPLEMENTED` | `TESTED` | N/A (execution integrity) |
| `Spectral-Cert` (`SHIELD-R5`) & `EdgeGate-SLALOM` (`SHIELD-R4`) contracts | `CONTRACTS_IMPLEMENTED` | `TESTED_ABSTRACT_FIXTURES` | `NOT_EVALUATED` (quarantined) |
| `Spectator-LAVA` (`SHIELD-R1`) & `CutCert-Plexus` (`SHIELD-R2`) contracts | `CONTRACTS_IMPLEMENTED` | `TESTED_ABSTRACT_FIXTURES` | `NOT_EVALUATED` (quarantined) |
| `ENTER-PRS` (`ENG-PRS` v0.1.0) & `Pullback-XPASS` (`SHIELD-R3`) contracts | `CONTRACTS_IMPLEMENTED` | `TESTED_ABSTRACT_FIXTURES` | `NOT_EVALUATED` (quarantined) |
| `Transfer-Cert` (`SHIELD-R6`) & `enter-genomics shield` CLI | `CONTRACTS_IMPLEMENTED` | `TESTED_ABSTRACT_FIXTURES` | `NOT_EVALUATED` (quarantined) |

## ENTER-DISCRIMINATE (`DISC-R1`–`DISC-R14`) & ENTER-EVIDENCE (`EV-R1`–`EV-R12`)

| Capability | Implementation status | Test status | Scientific validation |
|---|---|---|---|
| P0 math/contract fixes (scale-invariant geometry, inertia vs rank, refinement witness, dependence status, certificate bijection) | `IMPLEMENTED` | `TESTED` | N/A (mathematical & contract integrity) |
| `Enter-Genomics-Algos-A` v1.1 solvers (`DISC-R11`–`DISC-R14`) & `DISC-R1`–`DISC-R10` diagnostics | `EXPERIMENTAL` | `TESTED` | `NOT_EVALUATED` (quarantined, `BAR_INCREMENT = 0`) |
| `ENTER-EVIDENCE` contracts & diagnostics (`EV-R1`–`EV-R12`), `ERR-001..010` errata & `ENTER-CLAIM-LINT` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` (quarantined, `BAR_INCREMENT = 0`) |
| `ENTER-LINEAGE` manuscript identity, `EG-ALG-05` withdrawal & `Host-C-*` documentary-only guard | `IMPLEMENTED` | `TESTED` | N/A (governance integrity) |

## ENTER-SIS 4.0 Integrity, Data & Multimodal Extensions (`v0.4.0`)

| ID | Capability | Implementation | Test status | Scientific validation |
|---|---|---|---|---|
| `CAP-SIS31-001` | Incompatible `MarginalQTL` vs `MolecularPredictionWeight` guards | `IMPLEMENTED` | `TESTED` | Enforced under `python -O` |
| `CAP-SIS31-002` | `DatasetLineage`, `OverlapClassification` & replication accounting | `IMPLEMENTED` | `TESTED` | Enforced (`PP.H4` cannot increment) |
| `CAP-SIS31-003` | `ValidationWitness`, `MethodExecutionWitness` & `PromotionDecision` | `IMPLEMENTED` | `TESTED` | Enforced (`REFERENCE_COMPARED` gated) |
| `CAP-SIS31-004` | `ENTER-Data` registry, content-addressed cache & GWAS integrity | `IMPLEMENTED` | `TESTED` | Structural & EOF verified |
| `CAP-SIS31-005` | Centralized kernels, longitudinal design & predictive validation | `IMPLEMENTED` | `TESTED` | Analytical & regression tested |
| `CAP-SIS31-006` | Experimental multimodal extensions (`extensions/*`) | `EXPERIMENTAL` | `TESTED` | `ADR-005` quarantined |
| `CAP-SIS31-007` | Study 103E A–G manifests & 25-scenario regression benchmark | `IMPLEMENTED` | `TESTED` | 25/25 scenarios verified |

## External scientific validation coverage (`ENTER-VALIDATE 2.0`)

External validation is tracked separately from software implementation and unit testing across five non-collapsed dimensions (`V1`–`V5`). See [Scientific Validation Status Dashboard](validation/validation-status.md) and [docs/catalog/validation.json](catalog/validation.json).

| Engine / capability group | Implementation | Software tests | V1 | V2 | V3 | V4 | V5 | Evidence |
|---|---|---|---|---|---|---|---|---|
| `ENTER-Core` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-core.md) |
| `ENTER-LDSC` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-ldsc.md) |
| `ENTER-MAGMA` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-magma.md) |
| `ENTER-TWAS` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-twas.md) |
| `ENTER-COLOC` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-coloc.md) |
| `ENTER-MR` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-mr.md) |
| `CGR-Enter` | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/cgr-enter.md) |
| `ENTER-FMAP` | `EXPERIMENTAL` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-fmap.md) |
| `ENTER-PRS` | `EXPERIMENTAL` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-prs.md) |
| `ENTER-Genomics` orchestration | `IMPLEMENTED` | `TESTED` | `NE` | `NE` | `NE` | `NE` | `NE` | [Card](validation/engines/enter-genomics.md) |

## Multi-axis scientific maturity and controlled status vocabulary (ENTER-DOCS 2.0)

Software implementation (`IMPLEMENTED`, `TESTED`) is separated from empirical validation (`V1`–`V5`) and evidence classification (`E0`–`E5`):

- **Software implementation:** `DOCUMENTED_ONLY`, `IMPLEMENTED`, `PARTIAL`, `UNAVAILABLE`, `EXPERIMENTAL`, `WITHDRAWN`, `UNKNOWN`.
- **Test execution:** `NOT_RUN`, `PASSED`, `FAILED`, `PARTIAL`, `UNKNOWN`.
- **Validation execution & adjudication:** `REGISTERED`, `NOT_EVALUATED`, `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, `EXECUTED`, `PASSED`, `FAILED`, `INCONCLUSIVE`, `UNKNOWN`.
- **Evidence revision compatibility:** `REVISION_MATCHED`, `TARGET_REVISION_UNVERIFIED`, `REVISION_MISMATCH`, `STALE`, `SUPERSEDED`.

Blocked states (`BLOCKED_DATA`, `BLOCKED_CAPABILITY`) and `NOT_EVALUATED` are never coerced to `PASSED` or `0.0`. See [`docs/evidence/capability-evidence-matrix.md`](evidence/capability-evidence-matrix.md) and [`docs/scientific-status.md`](scientific-status.md).
