---
document_id: DOC-VAL-ENG-008
title: "ENTER-FMAP — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-FMAP"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-fmap"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-FMAP — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

> **Experimental quarantine (`ADR-005`):** This engine is experimental and non-promotable. Mathematical reference agreement never removes quarantine automatically (`BAR_INCREMENT = 0`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-FMAP` |
| Core engine | `False` |
| Experimental (`ADR-005`) | `True` |
| Active registered studies | [EV-101](../studies/EV-101.md), [EV-102](../studies/EV-102.md), [EV-103](../studies/EV-103.md), [EV-104](../studies/EV-104.md), [EV-105](../studies/EV-105.md), [EV-106](../studies/EV-106.md), [EV-107](../studies/EV-107.md), [EV-108](../studies/EV-108.md) |
| Planned studies | None |
| Current status | Experimental |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Fine-mapping contracts, matrix representation, numerical rank, and credible-set semantics
- Observational equivalence, variant distinguishability, population resolution, molecular resolution, and partial identification
- Strict separation among software implementation, mathematical reference agreement, empirical validation, scientific identification, and experimental promotion

## Key interpretation boundary

> ENTER-FMAP is experimental and quarantined under `ADR-005`. A successful mathematical reference calculation never automatically removes `ADR-005` quarantine (`BAR_INCREMENT = 0`).
