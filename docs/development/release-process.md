---
document_id: DEV-REL-001
title: Release Process
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - release
  - versioning
  - gates
---
# Release Process

Before tagging a release: run `pytest tests/`, `python -O -m pytest tests/`, `enter-genomics verify-gates --all`, `tools/documentation/validate_documentation.py`, and `tools/documentation/check_documentation_drift.py`; update `CHANGELOG.md` and `CITATION.cff`.
