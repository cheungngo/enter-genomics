---
document_id: DOC-ENG-PRS-001
title: "ENTER-PRS Engine Guide"
document_type: engine_guide
component: ENTER-PRS
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-prs
  - enter_prs
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-prs.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-PRS (`enter-prs` v0.1.0)

> **Experimental research — ADR-005**
>
> This package is quarantined for research and evaluation only. Automatic scientific promotion is disabled (`BAR_INCREMENT = 0`).

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-PRS` |
| Package & version | `enter-prs` (`0.1.0`) |
| Python namespace | `enter_prs` |
| Workspace path | `packages/enter-prs/` ([Package README](../../packages/enter-prs/README.md)) |
| Lifecycle | Experimental (`ADR-005`) |
| Scientific role | Polygenic score transfer contracts and representational compatibility. |
| Registered ENTER-VALIDATE studies | [EV-201](../validation/studies/EV-201.md), [EV-202](../validation/studies/EV-202.md), [EV-203](../validation/studies/EV-203.md), [EV-204](../validation/studies/EV-204.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

Quarantined under ADR-005. Polygenic score transfer across ancestries or cohorts is not clinically validated (`E5` out of scope).

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-prs.md`](../validation/engines/enter-prs.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
