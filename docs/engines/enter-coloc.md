---
document_id: DOC-ENG-COLOC-001
title: "ENTER-COLOC Engine Guide"
document_type: engine_guide
component: ENTER-COLOC
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-coloc
  - enter_coloc
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-coloc.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-COLOC (`enter-coloc` v3.1.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-COLOC` |
| Package & version | `enter-coloc` (`3.1.0`) |
| Python namespace | `enter_coloc` |
| Workspace path | `packages/enter-coloc/` ([Package README](../../packages/enter-coloc/README.md)) |
| Lifecycle | Core |
| Scientific role | Shared-signal colocalization, HyPrColoc, and prior sensitivity analysis. |
| Registered ENTER-VALIDATE studies | [EV-106](../validation/studies/EV-106.md), [EV-108](../validation/studies/EV-108.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Colocalization posteriors depend on priors, locus boundaries, and causal-count assumptions; PP.H4 does not prove vertical pleiotropy.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-coloc.md`](../validation/engines/enter-coloc.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
