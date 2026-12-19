---
document_id: DOC-ENG-FMAP-001
title: "ENTER-FMAP Engine Guide"
document_type: engine_guide
component: ENTER-FMAP
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-fmap
  - enter_fmap
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-fmap.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-FMAP (`enter-fmap` v0.1.0)

> **Experimental research — ADR-005**
>
> This package is quarantined for research and evaluation only. Automatic scientific promotion is disabled (`BAR_INCREMENT = 0`).

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-FMAP` |
| Package & version | `enter-fmap` (`0.1.0`) |
| Python namespace | `enter_fmap` |
| Workspace path | `packages/enter-fmap/` ([Package README](../../packages/enter-fmap/README.md)) |
| Lifecycle | Experimental (`ADR-005`) |
| Scientific role | Fine-mapping diagnostics, observational equivalence, and partial identification. |
| Registered ENTER-VALIDATE studies | [EV-101](../validation/studies/EV-101.md), [EV-102](../validation/studies/EV-102.md), [EV-103](../validation/studies/EV-103.md), [EV-104](../validation/studies/EV-104.md), [EV-105](../validation/studies/EV-105.md), [EV-106](../validation/studies/EV-106.md), [EV-107](../validation/studies/EV-107.md), [EV-108](../validation/studies/EV-108.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Quarantined under ADR-005. Fine-mapping credible sets remain sensitive to LD mismatch and observational equivalence.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-fmap.md`](../validation/engines/enter-fmap.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
