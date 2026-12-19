---
document_id: DOC-ENG-MR-001
title: "ENTER-MR Engine Guide"
document_type: engine_guide
component: ENTER-MR
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-mr
  - enter_mr
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-mr.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-MR (`enter-mr` v1.0.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-MR` |
| Package & version | `enter-mr` (`1.0.0`) |
| Python namespace | `enter_mr` |
| Workspace path | `packages/enter-mr/` ([Package README](../../packages/enter-mr/README.md)) |
| Lifecycle | Core |
| Scientific role | Mendelian randomization, instrument diagnostics, and identification sensitivity. |
| Registered ENTER-VALIDATE studies | [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md), [EV-403](../validation/studies/EV-403.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Causal point identification requires untestable exclusion-restriction and no-horizontal-pleiotropy assumptions; numerical convergence is not identification.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-mr.md`](../validation/engines/enter-mr.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
