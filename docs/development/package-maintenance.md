---
document_id: DEV-PKG-001
title: Package Maintenance
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - packages
  - maintenance
  - legacy
---
# Package Maintenance

Each engine under `packages/<engine>/` retains its own `pyproject.toml`, `README.md`, and legacy namespace. Update `compatibility.toml` and regenerate `docs/catalog/packages.json` whenever a package version changes.
