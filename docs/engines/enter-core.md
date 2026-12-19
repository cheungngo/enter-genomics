---
document_id: DOC-ENG-CORE-001
title: "ENTER-Core Engine Guide"
document_type: engine_guide
component: ENTER-Core
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-core
  - enter_core
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-core.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-Core (`enter-core` v2.1.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-CORE` |
| Package & version | `enter-core` (`2.1.0`) |
| Python namespace | `enter_core` |
| Workspace path | `packages/enter-core/` ([Package README](../../packages/enter-core/README.md)) |
| Lifecycle | Core |
| Scientific role | Shared statistical kernels, typed missingness (`MISS != 0.0`), calibration, and ENTER-SIS 4.0 contracts. |
| Registered ENTER-VALIDATE studies | [EV-103](../validation/studies/EV-103.md), [EV-105](../validation/studies/EV-105.md), [EV-303](../validation/studies/EV-303.md), [EV-304](../validation/studies/EV-304.md), [EV-404](../validation/studies/EV-404.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Kernel numerical correctness (`V1`) does not establish empirical reliability or causal identification in downstream engines.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-core.md`](../validation/engines/enter-core.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
