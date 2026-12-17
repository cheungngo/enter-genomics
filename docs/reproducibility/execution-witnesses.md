---
document_id: REPRO-WIT-001
title: Execution Witnesses
document_type: reproducibility
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-010
keywords:
  - witnesses
  - execution
  - L2
---
# Execution Witnesses

Every executed DAG task emits an execution witness into Ledger `L2` (`execution`), recording task ID, engine, status, and SHA-256 artifact checksums verified by `enter-genomics verify-ledger`.
