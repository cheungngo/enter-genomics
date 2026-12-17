---
document_id: LLM-DBG-001
title: Debugging Context for LLMs
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - debugging
  - llm
  - errors
---
# Debugging Context for LLMs

Start by inspecting `enter-genomics doctor --json`, `docs/reference/error-codes.md`, and the failing test in `tests/`. Check whether the error is an intentional fail-closed guard (`MissingnessViolationError`, `GovernancePromotionError`, `ManifestValidationError`) before changing code.
