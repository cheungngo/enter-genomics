---
document_id: DOC-VAL-ENG-005
title: "ENTER-COLOC — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-COLOC"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-coloc"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-COLOC — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-COLOC` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-106](../studies/EV-106.md), [EV-108](../studies/EV-108.md), [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md) |
| Planned studies | `EV-508` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Wakefield approximate Bayes factors, H0-H4 posterior interpretation, and prior sensitivity
- Locus density, shared variant coverage, multiple causal variants, and distinct LD-correlated signals
- Cross-population comparisons, molecular evidence resolution, and reference implementation parity

## Key interpretation boundary

> `PP.H4 ≈ 1` does not imply causal mediation and does not imply a unique causal gene (illustrated by competing aortic CCDC71L and PRKAR2B signals in Study 083DvA).
