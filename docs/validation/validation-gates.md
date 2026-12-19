---
document_id: DOC-VAL-009
title: "Sixteen External Validation Gates (VAL-01–VAL-16)"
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
# Sixteen External Validation Gates (`VAL-01`–`VAL-16`)

External validation gates `VAL-01`–`VAL-16` are maintained separately from ENTER-Genomics Platform Gates `A`–`P`. Passing an external `VAL-XX` gate never automatically implies passing a platform gate, and vice versa (see [Platform Gates Crosswalk](crosswalks/platform-gates-to-validation.md)).

| Gate | Validation subject | Historical 0.1.0 pilot status | Current v0.4.0 verified status |
|---|---|---|---|
| `VAL-01` | Public accessibility | `PASSED` | `NOT_STARTED` |
| `VAL-02` | Frozen data identity and checksums | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-03` | No synthetic genomic substitution | `PASSED` | `NOT_STARTED` |
| `VAL-04` | Scientific capability verification | `PASSED` | `NOT_STARTED` |
| `VAL-05` | Independent comparator execution | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-06` | Numerical correctness evaluation | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-07` | Statistical identification evaluation | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-08` | Typed missingness integrity | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-09` | Dataset dependence audit | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-10` | Negative controls | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-11` | Locked held-out evaluation | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-12` | Statistical uncertainty | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-13` | Retention of negative findings | `PASSED` | `NOT_STARTED` |
| `VAL-14` | Offline reproducibility | `BLOCKED_DATA` | `NOT_STARTED` |
| `VAL-15` | Experimental quarantine | `PASSED` | `NOT_STARTED` |
| `VAL-16` | Independent scientific review | `NOT_STARTED` | `NOT_STARTED` |

## Governance rules for gate reporting

- `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, and `BLOCKED_COMPARATOR` can never be converted into `PASSED` (`VALDOC-INV-004`).
- `NOT_APPLICABLE` requires an explicit protocol-grounded justification (`VD-015`).
- Historical 0.1.0 pilot statuses are preserved strictly as historical records (`VALDOC-INV-020`).

