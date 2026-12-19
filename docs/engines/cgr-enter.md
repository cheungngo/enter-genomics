---
document_id: DOC-ENG-CGR-001
title: "CGR-Enter Engine Guide"
document_type: engine_guide
component: CGR-Enter
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - cgr-enter
  - cgr_enter
  - engine
  - validation
related_documents:
  - docs/validation/engines/cgr-enter.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# CGR-Enter (`cgr-enter` v8.1.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-CGR` |
| Package & version | `cgr-enter` (`8.1.0`) |
| Python namespace | `cgr_enter` |
| Workspace path | `packages/cgr-enter/` ([Package README](../../packages/cgr-enter/README.md)) |
| Lifecycle | Core |
| Scientific role | Multi-omic biological context integration, spatial geometry, and perturbation auditing. |
| Registered ENTER-VALIDATE studies | [EV-107](../validation/studies/EV-107.md), [EV-302](../validation/studies/EV-302.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md), [EV-403](../validation/studies/EV-403.md), [EV-404](../validation/studies/EV-404.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Multi-omic context aggregation must preserve `N_analysis_methods != N_independent_datasets` and cannot escalate to causal or clinical claims.

## Validation and API references

- Engine validation card: [`docs/validation/engines/cgr-enter.md`](../validation/engines/cgr-enter.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
