---
document_id: DOC-VAL-REP-006
title: "Unresolved Validation Obligations"
document_type: validation-report
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - enter-validate
  - scientific-governance
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Unresolved Validation Obligations

1. **Distinct Git commit capture (`NF-001`):** Update `enter-validate` dispatcher so `target_commit` and `validator_commit` are independently verified and distinct.
2. **Empirical study execution (`NF-002`):** Implement study-specific empirical runners beyond preflight for `EV-101`–`EV-404`.
3. **Public dataset acquisition (`VAL-02`):** Populate and checksum-verify all eligible public genomic datasets to unblock the 10 `BLOCKED_DATA` gates.
4. **Version-bound v2.0 governance execution:** Run `GOV-001`–`GOV-036` at `G1`–`G3` against a pinned `enter-genomics` commit.
5. **Coverage for 0.4.0 packages (`NF-004`):** Register validation studies for `enter-cell` and `enter-spatial`.
6. **Independent external reproduction (`VAL-16`):** Complete independent third-party reproduction and review.

