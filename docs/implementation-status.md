---
document_id: DOC-STATUS-001
title: Implementation Status Matrix
document_type: status
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.1"
source_revision: null
keywords:
  - status
  - maturity
  - capabilities
  - verification
related_documents:
  - docs/catalog/capabilities.json
  - docs/known-limitations.md
---
# Implementation Status

Software implementation, automated testing, and scientific validation are tracked independently. Machine-readable equivalent: `docs/catalog/capabilities.json`.

## Status definitions

`PLANNED`, `STUB`, `PARTIAL`, `IMPLEMENTED`, `TESTED`, `EXPERIMENTAL`, `DEPRECATED`, `UNAVAILABLE`, `UNKNOWN`.

## Platform capability matrix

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
| `CAP-PLATFORM-009` | Typed computational abstention (`ENTER-ABSTAIN` / `EG-704`) & per-result claim ceilings | `IMPLEMENTED` | `TESTED` | N/A (execution integrity) |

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
