---
document_id: DOC-ENG-TWAS-001
title: "ENTER-TWAS Engine Guide"
document_type: engine_guide
component: ENTER-TWAS
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-twas
  - enter_twas
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-twas.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-TWAS (`enter-twas` v3.1.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-TWAS` |
| Package & version | `enter-twas` (`3.1.0`) |
| Python namespace | `enter_twas` |
| Workspace path | `packages/enter-twas/` ([Package README](../../packages/enter-twas/README.md)) |
| Lifecycle | Core |
| Scientific role | Molecular prediction, TWAS, SMR/HEIDI, and dense-locus fine-mapping. |
| Registered ENTER-VALIDATE studies | [EV-105](../validation/studies/EV-105.md), [EV-106](../validation/studies/EV-106.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Molecular prediction weights are not marginal QTL effects; a TWAS association does not by itself establish causal mediation or mechanism.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-twas.md`](../validation/engines/enter-twas.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
