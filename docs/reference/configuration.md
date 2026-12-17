---
document_id: REF-CFG-001
title: Configuration Reference
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - configuration
  - compatibility
  - pyproject
---
# Configuration Reference

Platform configuration is governed by:
- `pyproject.toml`: build system, Python `>=3.11`, optional extras, `enter-genomics` console script, and `uv` workspace members.
- `compatibility.toml`: authoritative component imported versions, coordinated target versions, legacy SIS levels, and `bar_increment = 0`.
- Study Manifest v1 JSON/YAML files (see [Manifests Reference](manifests.md)).
