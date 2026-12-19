---
document_id: DOC-VAL-010
title: "Validation Outcome States and Snapshot Freshness"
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
# Validation Outcome States and Snapshot Freshness

## Ten authoritative validation outcome states (`enter-validate@4d9f5b2ef2`)

| State | Documentation meaning |
|---|---|
| `PASSED` | Applicable acceptance requirements were satisfied |
| `FAILED` | Executed evaluation failed scientific acceptance criteria |
| `INCONCLUSIVE` | Evidence cannot resolve the question (distinct from `FAILED`) |
| `BLOCKED_DATA` | Required eligible public data unavailable |
| `BLOCKED_CAPABILITY` | Required target functionality or empirical runner unavailable |
| `BLOCKED_COMPARATOR` | Required reference comparator unavailable |
| `INVALID_EVIDENCE` | Evidence integrity or provenance check failed |
| `EXECUTION_ERROR` | Operational failure prevented evaluation |
| `NOT_STARTED` | Evaluation has not begun (distinct from `BLOCKED_DATA`) |
| `NOT_APPLICABLE` | Evaluation does not apply under the declared protocol (requires justification) |

## Five documentation snapshot freshness states

`CURRENT`, `HISTORICAL`, `STALE`, `SUPERSEDED`, and `TARGET_REVISION_UNVERIFIED` describe documentation snapshot freshness only and are never treated as scientific validation outcomes.

