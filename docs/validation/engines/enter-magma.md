---
document_id: DOC-VAL-ENG-003
title: "ENTER-MAGMA — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-MAGMA"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-magma"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-MAGMA — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-MAGMA` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-302](../studies/EV-302.md), [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md) |
| Planned studies | `EV-505`, `EV-506` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- SNP-to-gene assignment, gene-level association, competitive pathway analysis, and self-contained gene-set testing
- LD dependence, gene-size sensitivity, background-universe selection, and multiple-testing control
- Distinction among Official MAGMA analysis, ENTER-MAGMA estimator, ACAT-based gene aggregation, custom competitive enrichment, and curated biological program scoring

## Key interpretation boundary

> Each gene-aggregation and pathway-scoring estimator requires its own method identity and evidence record; custom enrichment is not equivalent to an official MAGMA binary run.
