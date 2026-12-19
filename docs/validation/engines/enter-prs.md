---
document_id: DOC-VAL-ENG-009
title: "ENTER-PRS — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-PRS"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-prs"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-PRS — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

> **Experimental quarantine (`ADR-005`):** This engine is experimental and non-promotable. Mathematical reference agreement never removes quarantine automatically (`BAR_INCREMENT = 0`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-PRS` |
| Core engine | `False` |
| Experimental (`ADR-005`) | `True` |
| Active registered studies | [EV-201](../studies/EV-201.md), [EV-202](../studies/EV-202.md), [EV-203](../studies/EV-203.md), [EV-204](../studies/EV-204.md) |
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

- Score construction, variant matching, allele harmonization, prediction performance, and population shift
- Directional transfer, distributional sensitivity, ensemble geometry, component attribution, calibration, and independent evaluation
- Four-level performance audit separation: Level A (published retrieved), Level B (published checked), Level C (independently reproduced), Level D (externally evaluated)

## Key interpretation boundary

> ENTER-PRS is experimental (`ADR-005`). The historical `PGS005000` pilot belongs to Level A (`LEVEL_A_PUBLISHED_RETRIEVED`) and does not establish independent reproduction, ancestry transfer, or clinical utility.
