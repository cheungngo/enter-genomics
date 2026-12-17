---
document_id: GS-ENV-001
title: Environment and Runtime Support
document_type: guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - environment
  - python
  - dependencies
---
# Environment and Runtime Support

- **Python:** `>=3.11` (verified on Python 3.11 and 3.12 in workspace test runs).
- **Optimized mode (`python -O`):** All scientific guards use explicit conditionals and exceptions rather than `assert`, so `python -O -m pytest tests/` enforces identical invariants (`INV-012`).
- **Offline execution:** `enter-genomics report --offline` generates self-contained HTML without network access.
