---
document_id: DOC-VAL-021
title: "Scientific Validation Limitations"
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
# Scientific Validation Limitations

1. **Unverified target Git revision (`TARGET_REVISION_UNVERIFIED`):** Current snapshot metadata pins `enter-validate` (`4d9f5b2ef2`) but awaits a verified `enter-genomics 0.4.0` Git commit SHA from a live version-bound run.
2. **Dispatcher provenance gap (`NF-001`):** Inspected `enter-validate` dispatcher assigns the same repository SHA to both `target_commit` and `validator_commit`; distinct revision capture is required before version-bound passes.
3. **Empirical runner preflight only (`NF-002`):** Inspected `empirical`, `locked`, and `reproduction` branches emit preflight artifacts with unset acceptance decisions (`BLOCKED_CAPABILITY`).
4. **Historical pilot scope (`NF-003`):** The 0.1.0 pilot covered `GOV-001`–`GOV-018` and `PGS005000` metadata retrieval (`LEVEL_A`), with `10/16` gates `BLOCKED_DATA` and `VAL-16 = NOT_STARTED`.
5. **Unregistered 0.4.0 packages (`NF-004`):** `enter-cell` and `enter-spatial` do not yet have registered study entries in `enter-validate/registries/validation/engine_coverage.toml`.
6. **No clinical validity:** Prospective and clinical evidence (`E5`) lie outside ENTER-VALIDATE.

