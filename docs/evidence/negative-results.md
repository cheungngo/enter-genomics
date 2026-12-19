---
document_id: DOC-EVID-004
title: Negative, Contradictory, and Inconclusive Results Register
document_type: evidence-register
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - negative-results
  - falsification
  - contradictions
  - historical-evidence
related_documents:
  - docs/validation/reports/negative-findings.md
  - docs/validation/unresolved-obligations.md
---
# Negative, Contradictory, and Inconclusive Results Register

Under falsification-first validation, failed, blocked, contradictory, and inconclusive outcomes are permanent scientific outputs. When a software defect is repaired, the original historical finding is retained alongside the new re-evaluation record (`Original Revision -> Finding -> Fix -> New Revision -> Re-evaluation`).

| Finding ID | Study | Capability | Target revision | Outcome | Scientific consequence | Re-evaluation status |
|---|---|---|---|---|---|---|
| `NEG-HIST-001` | `EV-404` (0.1.0 pilot) | `CAP-PLATFORM-CLAIM-GOVERNANCE` | Historical pre-0.4.0 (`TARGET_REVISION_UNVERIFIED`) | `HISTORICAL_SCOPE_LIMITED` (`GOV-001`–`GOV-018` only) | Cannot be cited as pass evidence for full ENTER-VALIDATE 2.0 `GOV-001`–`GOV-036` on `0.4.0` | Pending `0.4.0` commit execution |
| `NEG-HIST-002` | `EV-201` / `PGS005000` pilot | `CAP-PRS-TRANSFER-CONTRACT` | Historical pilot (`D08`/`D09`) | `HISTORICAL_PILOT_ONLY` | Does not establish platform-wide PRS transfer validity; ADR-005 quarantine remains active | Pending version-bound `0.4.0` execution |
| `NEG-GAP-001` | `N/A` | `CAP-CELL-PSEUDOBULK`, `CAP-SPATIAL-RESTRICTED-NULL` | `0.4.0` | `NO_REGISTERED_EV_STUDY` | Single-cell and spatial packages have zero registered ENTER-VALIDATE 2.0 studies | Registration open (`OBL-006`) |

See also [`docs/validation/reports/negative-findings.md`](../validation/reports/negative-findings.md).
