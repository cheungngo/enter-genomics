---
document_id: DOC-ENG-MAGMA-001
title: "ENTER-MAGMA Engine Guide"
document_type: engine_guide
component: ENTER-MAGMA
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-magma
  - enter_magma
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-magma.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-MAGMA (`enter-magma` v3.0.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-MAGMA` |
| Package & version | `enter-magma` (`3.0.0`) |
| Python namespace | `enter_magma` |
| Workspace path | `packages/enter-magma/` ([Package README](../../packages/enter-magma/README.md)) |
| Lifecycle | Core |
| Scientific role | Variant-to-gene mapping, gene-level association, and competitive gene-set enrichment. |
| Registered ENTER-VALIDATE studies | [EV-302](../validation/studies/EV-302.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Window-based variant-to-gene assignment and competitive gene-set p-values do not establish causal gene mediation.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-magma.md`](../validation/engines/enter-magma.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
