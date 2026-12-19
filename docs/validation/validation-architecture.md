---
document_id: DOC-VAL-005
title: "External Validation Architecture"
document_type: validation-architecture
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
# External Validation Architecture

```text
ENTER-Genomics (0.4.0, ENTER-SIS 4.0)
    │  Scientific computation, estimation, identification contracts, L1-L7 governance
    ▼  (version-pinned target; zero runtime dependency on enter-validate)
ENTER-VALIDATE (2.0.0 @ 4d9f5b2ef2)
    │  20 preregistered studies, 12 comparators, 10 public datasets, 36 GOV challenges
    ▼  (verified, SHA-256-locked immutable snapshot export)
ENTER-Genomics Documentation (docs/validation/ + docs/catalog/validation*.json)
       Dashboard, 10 engine cards, 20 study pages, crosswalks, historical pilot, CI audit
```

## Documentation maintenance tiers

1. **Manually maintained scientific explanations** (`docs/validation/*.md`, `crosswalks/`, `reports/`).
2. **Deterministically generated evidence tables and catalogs** (`docs/validation/validation-status.md`, `studies/EV-*.md`, `engines/*.md`, `docs/catalog/validation*.json`) produced offline by `tools/validation_docs/`.
3. **Immutable historical snapshots** (`registries/external_validation/snapshots.lock.json`, `docs/validation/snapshots/historical/`).

