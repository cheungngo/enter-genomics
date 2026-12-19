---
document_id: DOC-VAL-CW-005
title: "Platform Gates A–P to Validation Gates VAL-01–VAL-16 Crosswalk"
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
# Platform Gates (`A`–`P`) to External Validation Gates (`VAL-01`–`VAL-16`)

`VAL-XX PASSED` does **not** equal `Platform Gate X PASSED`, and passing internal Platform Gates `A`–`P` does **not** establish external validation.

| Platform gate group | Related external validation gates | Key distinction |
|---|---|---|
| Gates `A`–`D` (Contracts, missingness, `python -O`) | `VAL-04`, `VAL-06`, `VAL-08` | Internal contract checks vs. external reference/empirical verification |
| Gates `E`–`H` (Provenance, witnesses, replay) | `VAL-01`, `VAL-02`, `VAL-14` | Local replay vs. frozen public-data offline reproduction |
| Gates `I`–`L` (Identification, independence, negative findings) | `VAL-07`, `VAL-09`, `VAL-10`, `VAL-13` | Internal guards vs. external empirical falsification |
| Gates `M`–`P` (Quarantine, claims, release audit) | `VAL-03`, `VAL-05`, `VAL-11`, `VAL-12`, `VAL-15`, `VAL-16` | Internal release readiness vs. locked held-out evaluation and third-party review |

