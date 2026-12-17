---
document_id: REF-MAN-001
title: Study Manifest v1 Reference
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - manifest
  - study
  - schema
---
# Study Manifest v1 Reference

Parsed and validated by `src/enter_genomics/workflow/manifest.py`.

| Field path | Type | Required | Validation rule |
|---|---|---|---|
| `schema_version` | string | Yes | Must equal `"1.0"` |
| `study.id` | string | Yes | Non-empty study identifier |
| `study.mode` | string | No | Defaults to `"synthetic_validation"`; `"empirical"` requires existing dataset paths (`INV-003`) |
| `study.seed` | int | No | Seed for deterministic named RNG streams |
| `data.genome_build` | string | Yes | Non-empty genome build (e.g. `"GRCh38"`) |
| `data.datasets` | object | No | Dataset definitions; empirical `path` entries must exist on disk |
| `analysis` | object | Yes | Must enable at least one engine (`ldsc`, `magma`, `twas`, `coloc`, `mr`, `cgr`) |
| `governance.experimental_promotion` | bool | No | `true` is rejected (`ADR-005` / `INV-011`) |
