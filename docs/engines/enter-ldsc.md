---
document_id: DOC-ENG-LDSC-001
title: "ENTER-LDSC Engine Guide"
document_type: engine_guide
component: ENTER-LDSC
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - enter-ldsc
  - enter_ldsc
  - engine
  - validation
related_documents:
  - docs/validation/engines/enter-ldsc.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/science/identification.md
---
# ENTER-LDSC (`enter-ldsc` v3.0.0)

## Scientific evidence card

| Property | Status |
|---|---|
| Engine ID | `ENG-LDSC` |
| Package & version | `enter-ldsc` (`3.0.0`) |
| Python namespace | `enter_ldsc` |
| Workspace path | `packages/enter-ldsc/` ([Package README](../../packages/enter-ldsc/README.md)) |
| Lifecycle | Core |
| Scientific role | SNP heritability, genetic correlation, and partitioned enrichment. |
| Registered ENTER-VALIDATE studies | [EV-301](../validation/studies/EV-301.md), [EV-401](../validation/studies/EV-401.md), [EV-402](../validation/studies/EV-402.md) |
| Validation dimensions (`V1`–`V5`) | `NOT_EVALUATED` for `0.4.0` (`TARGET_REVISION_UNVERIFIED`) |
| External reproducibility (`V4`) | `NOT_ESTABLISHED` |
| Clinical validation (`E5`) | `NOT_ESTABLISHED` |
| Evidentiary policy | `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`) |

## Critical interpretation boundary

LD-score regression estimates depend on reference panel ancestry match and sample-overlap assumptions; heritability is not causal mechanism.

## Validation and API references

- Engine validation card: [`docs/validation/engines/enter-ldsc.md`](../validation/engines/enter-ldsc.md)
- Capability-to-evidence matrix: [`docs/evidence/capability-evidence-matrix.md`](../evidence/capability-evidence-matrix.md)
- Identification & estimands: [`docs/science/identification.md`](../science/identification.md)
- Public Python API catalog: [`docs/catalog/public-api.json`](../catalog/public-api.json)
