---
document_id: DOC-EVID-003
title: Scientific Claim-to-Evidence Matrix
document_type: evidence-matrix
component: ENTER-Genomics
scope: governance
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - claims
  - evidence
  - interpretation-boundaries
  - BAR_INCREMENT
related_documents:
  - docs/governance/claims-policy.md
  - docs/governance/interpretation-boundaries.md
  - docs/science/identification.md
---
# Scientific Claim-to-Evidence Matrix

This matrix operationalizes `BAR_INCREMENT = 0` (`INV-001`) and `DISC-001`–`DISC-008` by pairing every scientific claim tier with its mandatory supporting evidence and explicitly insufficient substitutes.

| Scientific claim | Required evidence category | Insufficient evidence |
|---|---|---|
| The method executed successfully | Signed execution witness + manifest SHA-256 | Package installation or import alone |
| Numerical implementation matches specification | Verified independent reference comparison (`V1`, `E1`) | Passing internal unit tests alone |
| Method behaves reliably on real genomic data | Preregistered public-data evaluation (`V2`, `E2`–`E3`) | Synthetic end-to-end demonstration |
| Target scientific estimand is identified | Explicit identification proof, bounds, or assumption audit (`V3`) | Numerical convergence or extreme p-value |
| Finding is independently reproduced | Independent cohort/dataset replication (`V4`, `E4`) | Agreement of multiple estimators on shared data (`N_analysis_methods != N_independent_datasets`) |
| Governance prevents unsupported promotion | Version-bound `EV-404` challenge execution (`G1`–`G4`, `V5`) | Validator self-test (`G0`) alone |
| Biological mechanism is established | Mechanism-specific experimental/functional evidence | Gene or TWAS association alone |
| Clinical validity or clinical utility | Dedicated clinical validation (`E5`, outside programme scope) | Computational genomic evidence alone |

## Documentation interpretation policies (ENTER-DOCS 2.0)

- Study preregistration ≠ successful validation.
- Empirical execution ≠ empirical reliability.
- Reference agreement ≠ correctness of the scientific model.
- Passing a governance challenge ≠ accuracy of genomic estimation.
- Public dataset availability ≠ dataset independence.
- Validation of one revision or capability ≠ validation of subsequent revisions or the entire engine.
- Blocked validation (`BLOCKED_DATA`, `BLOCKED_CAPABILITY`) ≠ negative scientific result and ≠ `PASSED`.
