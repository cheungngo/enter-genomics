---
document_id: DOC-VAL-012
title: "Comparator Maturity Levels (C0–C5)"
document_type: validation-specification
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - enter-validate
  - scientific-governance
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Comparator Maturity Levels (`C0`–`C5`)

| Level | Meaning |
|---|---|
| `C0` | Comparator identified |
| `C1` | Comparator registered |
| `C2` | Comparator adapter available |
| `C3` | Known-answer verification completed |
| `C4` | Comparator executed on empirical data |
| `C5` | Comparator independently reproduced |

Reference comparators are never treated as causal ground truth (`reference_is_causal_ground_truth = false` in `comparators.toml`). See [Methods to Comparators Crosswalk](crosswalks/methods-to-comparators.md).

