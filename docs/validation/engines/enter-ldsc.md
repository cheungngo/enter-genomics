---
document_id: DOC-VAL-ENG-002
title: "ENTER-LDSC — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-LDSC"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-ldsc"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-LDSC — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-LDSC` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-301](../studies/EV-301.md), [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md) |
| Planned studies | `EV-502`, `EV-503`, `EV-504` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Heritability estimation, genetic covariance, genetic correlation, and LD-score computation
- Reference-panel requirements, local versus genome-wide estimation, sample overlap, and population compatibility
- Jackknife uncertainty and nonpositive heritability handling

## Key interpretation boundary

> A genetic correlation computed over selected candidate loci is not automatically a genome-wide genetic correlation (see Study 083DvB motivating case in `docs/validation/crosswalks/study-083-lessons.md`).
