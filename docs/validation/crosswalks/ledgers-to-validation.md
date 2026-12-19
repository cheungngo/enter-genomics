---
document_id: DOC-VAL-CW-004
title: "Seven Ledgers to External Validation Crosswalk"
document_type: validation-crosswalk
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
# Seven Ledgers (`L1`–`L7`) to External Validation Crosswalk

Recommended conceptual cross-references (never automatic gate equivalences):

| ENTER-Genomics ledger | ENTER-VALIDATE evidence | Related dimensions | Related gates |
|---|---|---|---|
| `L1` — Data | Eligibility, checksums, dataset source | `V2`, `V4` | `VAL-01`, `VAL-02`, `VAL-03` |
| `L2` — Execution | Execution witnesses, implementation identity | `V1`, `V4` | `VAL-04`, `VAL-14` |
| `L3` — Statistical | Comparators, estimates, uncertainty | `V1`, `V2` | `VAL-05`, `VAL-06`, `VAL-12` |
| `L4` — Identification | Ambiguity, weak instruments, discrimination | `V3` | `VAL-07` |
| `L5` — Independence | Dependence graph and overlap audit | `V3`, `V4` | `VAL-09` |
| `L6` — Validation | Negative controls, reference and locked evaluation | `V1`–`V5` | `VAL-10`, `VAL-11`, `VAL-16` |
| `L7` — Claims | Scientific claim verdicts and escalation controls | `V3`, `V5` | `VAL-08`, `VAL-13`, `VAL-15` |

External validation references never mutate original computational records; if a later validation contradicts an earlier computational record, both are preserved.

