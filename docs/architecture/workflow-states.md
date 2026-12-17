---
document_id: ARCH-STATE-001
title: Workflow States
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - workflow-states
  - observation-state
  - status
---
# Workflow States

Result states are separated across orthogonal enums in `src/enter_genomics/contracts/results.py`:
- `ObservationState`: `OBSERVED`, `OBSERVED_UNDERPOWERED`, `MISSING`, `NOT_REQUESTED`, `NOT_RUN`, `UNAVAILABLE`, `FAILED`, `UNSUPPORTED`.
- `IdentificationState`: `POINT_IDENTIFIED_UNDER_ASSUMPTIONS`, `PARTIALLY_IDENTIFIED`, `WEAKLY_IDENTIFIED`, `UNIDENTIFIED`, `NOT_APPLICABLE`.
- `ValidationState`: `ANALYTICALLY_VERIFIED`, `REFERENCE_COMPARED`, `CALIBRATED_WITHIN_SCOPE`, `COMPUTED_UNVALIDATED`, `NOT_VALIDATED`.
