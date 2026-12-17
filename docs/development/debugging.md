---
document_id: DEV-DBG-001
title: Debugging Guide
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - debugging
  - doctor
  - diagnostics
---
# Debugging Guide

1. Run `enter-genomics doctor --json` to confirm all seven engines and 9 registries are healthy.
2. Run `enter-genomics validate <manifest>` to isolate manifest vs. runtime errors.
3. Run `enter-genomics lint-ast src` and `python -O -m pytest tests/` to detect guard regressions.
