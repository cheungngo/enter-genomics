---
document_id: DEV-CONV-001
title: Coding Conventions
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-012
keywords:
  - conventions
  - python-O
  - typing
---
# Coding Conventions

- Never use bare `assert` for scientific guards (`INV-012`); raise typed domain exceptions (`MissingnessViolationError`, `ManifestValidationError`, `GovernancePromotionError`).
- Freeze result payloads via `freeze_value` and frozen dataclasses.
- Keep all cross-package paths repository-relative.
