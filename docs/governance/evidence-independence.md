---
document_id: GOV-INDEP-001
title: Evidence Independence
document_type: governance
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-006
keywords:
  - independence
  - replication
  - overlap
---
# Evidence Independence (`INV-006` / `DISC-006`)

Running multiple engines (for example, LDSC, MAGMA, TWAS, COLOC, and MR) on overlapping GWAS summary statistics does not multiply independent sample size. `src/enter_genomics/evidence/graph.py` explicitly computes `independent_primary_datasets` so estimator agreement is never mistaken for independent replication.
