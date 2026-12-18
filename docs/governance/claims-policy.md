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

## ENTER-SIS 3.1 Additions (v0.3.0)

- `_infer_evidence_direction()` defaults to `EvidenceDirection.INCONCLUSIVE` unless an explicit direction or declared hypothesis policy threshold is supplied.
- `PromotionPolicy.evaluate_promotion()` returns an explainable `PromotionDecision` enforcing `ValidationWitness`, `IdentificationState`, `ObservationState`, and `BAR_INCREMENT == 0`.
- `lint_manuscript_claims()` enforces 15 prohibited wording patterns with conservative alternatives.
