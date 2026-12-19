---
document_id: DOC-REP-007
title: Cross-Repository Validation Provenance and Reproducibility Terminology
document_type: reproducibility
component: ENTER-Genomics
scope: cross-repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - reproducibility
  - provenance
  - validation
  - checksums
related_documents:
  - validation.lock.toml
  - docs/reproducibility/provenance.md
  - docs/validation/reproducibility.md
---
# Cross-Repository Validation Provenance and Reproducibility Terminology

> **Standing provenance rules:** `Verified checksum != Verified scientific interpretation` and `Repeatable execution != Independent replication`.

## Complete cross-repository evidence chain

Every accepted validation result imported into ENTER-Genomics must bind all eleven provenance links:

```text
ENTER-Genomics commit + ENTER-VALIDATE commit + Study protocol digest
  + Validation registry digests + Eligible dataset digests (D01–D10)
  + Pinned comparator identities + Execution environment digest
  + Preregistered acceptance criteria digest + Result artifact SHA-256
  + Evaluation adjudication artifact + Published documentation snapshot ID
```

## Standardized reproducibility terminology

| Concept | Definition |
|---|---|
| Artifact integrity | Stored file bytes match their recorded SHA-256 checksum |
| Execution repeatability | A compatible computational run can be re-executed without error |
| Numerical replay | Re-execution reproduces outputs within documented numerical tolerances |
| Reference comparison | Outputs agree with an independent mathematical comparator (`V1`) |
| External reproducibility | Findings are reproduced under independent external execution criteria (`V4`) |
| Independent replication | Scientific conclusions are supported by independent cohorts/datasets (`L5`) |
| Scientific generalizability | Conclusions hold beyond the evaluated population, ancestry, or study context |
