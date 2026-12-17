---
document_id: REF-STAT-001
title: Status Codes Reference
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - status-codes
  - enums
  - gates
---
# Status Codes Reference

- **GateStatus (`governance/gates.py`):** `PASSED`, `FAILED`, `NOT_RUN`, `INCONCLUSIVE`, `NOT_APPLICABLE`, `INVALID_EVIDENCE`, `BLOCKED`.
- **ObservationState (`contracts/results.py`):** `OBSERVED`, `OBSERVED_UNDERPOWERED`, `MISSING`, `NOT_REQUESTED`, `NOT_RUN`, `UNAVAILABLE`, `FAILED`, `UNSUPPORTED`.
- **ImplementationAvailability (`contracts/results.py`):** `contract_only`, `not_installed`, `available`, `probe_failed`, `executed`.
