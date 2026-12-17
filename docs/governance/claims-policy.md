---
document_id: GOV-CLAIMS-001
title: Claims Policy
document_type: governance
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-007
  - INV-008
keywords:
  - claims
  - linter
  - promotion
---
# Claims Policy

Claims are registered in `registries/claims.json` and audited via `enter-genomics lint-claims <manuscript>` (`src/enter_genomics/governance/linter.py`). Overclaiming association as causation (`DISC-001`), estimator agreement as replication (`DISC-006`), or computational output as clinical validity (`DISC-008`) is prohibited.
