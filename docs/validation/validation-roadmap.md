---
document_id: DOC-VAL-023
title: "Validation Integration Roadmap"
document_type: validation-guide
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
# Validation Integration Roadmap

- **Completed (`EG-VALDOC` Milestones 1–5):** Validation documentation domain (`docs/validation/`), pinned `enter-validate@4d9f5b2ef2` registries, 6 machine-readable catalogs (`docs/catalog/validation*.json`), 20 study pages, 10 engine cards, 8 offline verification/generation tools (`tools/validation_docs/`), 40 regression tests (`VD-001`–`VD-040`), and CI workflow (`.github/workflows/validation-documentation.yml`).
- **Next scientific milestones (in `enter-validate`):**
  1. Fix dispatcher to record distinct `target_commit` and `validator_commit` SHAs (`NF-001`).
  2. Implement empirical study runners beyond preflight (`NF-002`) and populate eligible public datasets (`VAL-02`).
  3. Execute `GOV-001`–`GOV-036` at `G1`–`G3` against a pinned `enter-genomics` commit.
  4. Register coverage for `enter-cell` and `enter-spatial` (`NF-004`).
  5. Complete independent external reproduction (`VAL-16`) and import verified evidence snapshots.

