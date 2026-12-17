---
document_id: DEV-SET-001
title: Development Setup
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - development
  - setup
  - editable
---
# Development Setup

Clone the repository and install all workspace packages in editable mode (`pip install -e ".[dev]" -e packages/enter-core ...` or `uv sync --all-packages`). Verify with `pytest tests/` and `python -O -m pytest tests/`.
