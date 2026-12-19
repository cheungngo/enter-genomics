---
document_id: DOC-VAL-ENG-000
title: Engine-Specific Validation Cards
document_type: validation-index
component: ENTER-Genomics
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engines
  - coverage
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Engine-Specific Validation Cards

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** This is a **registered coverage matrix, not a pass matrix**. Blanket engine-level passes are prohibited (`VALDOC-INV-006`).

| Engine | ID | Active registered studies | Planned studies | Scientific status |
|---|---|---|---|---|
| [ENTER-Core](enter-core.md) | `ENG-CORE` | `EV-103, EV-105, EV-303, EV-304, EV-404` | `EV-501` | Evidence pending verification |
| [ENTER-LDSC](enter-ldsc.md) | `ENG-LDSC` | `EV-301, EV-401, EV-402` | `EV-502, EV-503, EV-504` | Evidence pending verification |
| [ENTER-MAGMA](enter-magma.md) | `ENG-MAGMA` | `EV-302, EV-401, EV-402` | `EV-505, EV-506` | Evidence pending verification |
| [ENTER-TWAS](enter-twas.md) | `ENG-TWAS` | `EV-105, EV-106, EV-401, EV-402` | `EV-507` | Evidence pending verification |
| [ENTER-COLOC](enter-coloc.md) | `ENG-COLOC` | `EV-106, EV-108, EV-401, EV-402` | `EV-508` | Evidence pending verification |
| [ENTER-MR](enter-mr.md) | `ENG-MR` | `EV-401, EV-402, EV-403` | `EV-509` | Evidence pending verification |
| [CGR-Enter](cgr-enter.md) | `ENG-CGR` | `EV-107, EV-302, EV-401, EV-402, EV-403, EV-404` | `EV-510` | Evidence pending verification |
| [ENTER-FMAP](enter-fmap.md) | `ENG-FMAP` | `EV-101, EV-102, EV-103, EV-104, EV-105, EV-106, EV-107, EV-108` | `—` | Experimental |
| [ENTER-PRS](enter-prs.md) | `ENG-PRS` | `EV-201, EV-202, EV-203, EV-204` | `—` | Experimental |
| [ENTER-Genomics orchestration](enter-genomics.md) | `ENG-ORCHESTRATION` | `EV-401, EV-402, EV-403, EV-404` | — | Evidence pending verification |

## Workspace packages outside current ENTER-VALIDATE 2.0 coverage

`ENTER-Cell` (`packages/enter-cell`, `0.1.0`) and `ENTER-Spatial` (`packages/enter-spatial`, `0.1.0`) were introduced in `enter-genomics 0.4.0` and do not yet have registered study coverage in `enter-validate@4d9f5b2ef2`. They are tracked as open validation obligations (`NF-004`).
