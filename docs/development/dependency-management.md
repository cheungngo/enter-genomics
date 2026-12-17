---
document_id: DEV-DEPS-001
title: Dependency Management
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - dependencies
  - pyproject
  - uv
---
# Dependency Management

Root dependencies are intentionally minimal (`numpy>=1.24`, `scipy>=1.10`) so optional engines stay decoupled via `pyproject.toml` optional-dependency groups and `[tool.uv.workspace]`.
