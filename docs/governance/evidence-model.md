---
document_id: GOV-EVID-001
title: Evidence Model
document_type: governance
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-006
  - INV-007
  - INV-008
keywords:
  - evidence
  - axes
  - contradictions
---
# Evidence Model

Implemented in `src/enter_genomics/evidence/`:
- **12 Evidence Axes (`axes.py`)** separating genetic architecture, gene association, molecular prediction, colocalization, causal identification, biological context, and clinical evaluation.
- **14 Contradiction Categories (`contradictions.py`)** flagging discordant signals explicitly rather than averaging them away.
- **Evidence Independence Graph (`graph.py`)** tracking shared primary datasets so estimator agreement is never miscounted as independent replication (`INV-006`).
