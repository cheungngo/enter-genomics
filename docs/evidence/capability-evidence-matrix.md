---
document_id: DOC-EVID-002
title: Capability-to-Evidence Traceability Matrix
document_type: evidence-matrix
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - capability-evidence
  - traceability
  - V1-V5
  - E0-E5
related_documents:
  - docs/catalog/capability-evidence.json
  - docs/validation/validation-status.md
  - docs/implementation-status.md
---
# Capability-to-Evidence Traceability Matrix

Validation evidence is strictly **capability-scoped** and **revision-scoped**. Passing software tests or registering a study does not establish `V1`–`V5` validation, and `NOT_EVALUATED` means no version-bound ENTER-VALIDATE `0.4.0` evidence has been imported yet (it is neither `PASSED` nor `FAILED`).

| Capability ID | Engine | Impl | Tests | V1 | V2 | V3 | V4 | V5 | E-Level | Registered EV Studies |
|---|---|---|---|---|---|---|---|---|---|---|
| `CAP-CORE-MISSINGNESS` | `ENG-CORE` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-103](../validation/studies/EV-103.md), [EV-404](../validation/studies/EV-404.md) |
| `CAP-CORE-CALIBRATION` | `ENG-CORE` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-105](../validation/studies/EV-105.md), [EV-303](../validation/studies/EV-303.md), [EV-304](../validation/studies/EV-304.md) |
| `CAP-LDSC-HERITABILITY` | `ENG-LDSC` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-301](../validation/studies/EV-301.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| `CAP-LDSC-GENETIC-CORRELATION` | `ENG-LDSC` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-301](../validation/studies/EV-301.md), [EV-401](../validation/studies/EV-401.md) |
| `CAP-MAGMA-GENE-ASSOCIATION` | `ENG-MAGMA` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-302](../validation/studies/EV-302.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| `CAP-MAGMA-GENESET-ASSOCIATION` | `ENG-MAGMA` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-302](../validation/studies/EV-302.md), [EV-402](../validation/studies/EV-402.md) |
| `CAP-TWAS-MOLECULAR-PREDICTION` | `ENG-TWAS` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-105](../validation/studies/EV-105.md), [EV-106](../validation/studies/EV-106.md) |
| `CAP-TWAS-ASSOCIATION` | `ENG-TWAS` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-105](../validation/studies/EV-105.md), [EV-106](../validation/studies/EV-106.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| `CAP-COLOC-SHARED-SIGNAL` | `ENG-COLOC` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-106](../validation/studies/EV-106.md), [EV-108](../validation/studies/EV-108.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| `CAP-MR-IDENTIFICATION` | `ENG-MR` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md), [EV-403](../validation/studies/EV-403.md) |
| `CAP-CGR-CONTEXT-INTEGRATION` | `ENG-CGR` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-107](../validation/studies/EV-107.md), [EV-302](../validation/studies/EV-302.md), [EV-401](../validation/studies/EV-401.md), [EV-403](../validation/studies/EV-403.md), [EV-404](../validation/studies/EV-404.md) |
| `CAP-FMAP-OBSERVATIONAL-EQUIVALENCE` | `ENG-FMAP` | `EXPERIMENTAL` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-101](../validation/studies/EV-101.md), [EV-102](../validation/studies/EV-102.md), [EV-103](../validation/studies/EV-103.md), [EV-104](../validation/studies/EV-104.md), [EV-105](../validation/studies/EV-105.md), [EV-106](../validation/studies/EV-106.md), [EV-107](../validation/studies/EV-107.md), [EV-108](../validation/studies/EV-108.md) |
| `CAP-PRS-TRANSFER-CONTRACT` | `ENG-PRS` | `EXPERIMENTAL` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-201](../validation/studies/EV-201.md), [EV-202](../validation/studies/EV-202.md), [EV-203](../validation/studies/EV-203.md), [EV-204](../validation/studies/EV-204.md) |
| `CAP-CELL-PSEUDOBULK` | `ENG-CELL` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | `NO_REGISTERED_EV_STUDY` |
| `CAP-SPATIAL-RESTRICTED-NULL` | `ENG-SPATIAL` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | `NO_REGISTERED_EV_STUDY` |
| `CAP-PLATFORM-CLAIM-GOVERNANCE` | `ENG-PLATFORM` | `IMPLEMENTED` | `TESTED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `UNASSIGNED` | [EV-404](../validation/studies/EV-404.md) |

## Evidence scoping rule

Every future populated validation record must specify: `Capability x Method x Target Commit x Validator Commit x Dataset x Comparator x Endpoint x Assumptions x Dimension (V1–V5) x Acceptance Criteria`. Machine-readable source: [`docs/catalog/capability-evidence.json`](../catalog/capability-evidence.json).
