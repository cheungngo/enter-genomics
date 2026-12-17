---
document_id: GOV-EXP-001
title: Experimental Quarantine (ADR-005)
document_type: governance
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-011
keywords:
  - ADR-005
  - experimental
  - quarantine
---
# Experimental Quarantine (`ADR-005` / `INV-011`)

Experimental research code lives under `src/enter_genomics/experimental/` (and engine-specific experimental namespaces). `PromotionPolicy.assert_confirmatory_eligible` rejects any `ScientificResultV3(experimental=True)` unless explicitly overridden, and `validate_manifest` rejects `governance.experimental_promotion: true`.
