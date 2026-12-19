---
document_id: DOC-VAL-ENG-001
title: "ENTER-Core — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-Core"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-core"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-Core — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-CORE` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-103](../studies/EV-103.md), [EV-105](../studies/EV-105.md), [EV-303](../studies/EV-303.md), [EV-304](../studies/EV-304.md), [EV-404](../studies/EV-404.md) |
| Planned studies | `EV-501` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Statistical kernels, probability calculations, and multiple-testing adjustment (BH-FDR)
- ACAT Cauchy combination, matrix diagnostics, and numerical precision
- Typed missingness propagation (`MISS != 0.0`), mathematical contracts, and execution invariance under `python -O`

## Key interpretation boundary

> Correct numerical kernels do not automatically validate the downstream scientific procedure or biological interpretation that invokes those kernels.
