---
document_id: DOC-ENG-SPATIAL-001
title: "ENTER-Spatial Engine Guide"
document_type: engine_guide
component: ENTER-Spatial
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-spatial
  - enter_spatial
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-spatial.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-Spatial (`enter-spatial` v0.1.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-SPATIAL` |
| Package & version | `enter-spatial` (`0.1.0`) |
| Python namespace | `enter_spatial` |
| Workspace path | `packages/enter-spatial/` ([Package README](../../packages/enter-spatial/README.md)) |
| Lifecycle | ENTER-SIS 4.0 (`NO_REGISTERED_EV_STUDY`) |
| Scientific role | Spatial transcriptomics coverage auditing and restricted spatial null models. |
| Registered ENTER-VALIDATE studies | `NO_REGISTERED_EV_STUDY` |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Added in 0.4.0 with `NO_REGISTERED_EV_STUDY` in ENTER-VALIDATE 2.0. Spatial co-localization does not establish cell-autonomous causation.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-spatial.md`](../validation/engines/enter-spatial.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
