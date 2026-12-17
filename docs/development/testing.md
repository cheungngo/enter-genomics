---
document_id: DEV-TEST-001
title: Testing Strategy
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - testing
  - pytest
  - metamorphic
---
# Testing Strategy

`tests/` contains five suites:
- `tests/contracts/test_sis3_contracts.py` (ENTER-SIS 3.0 contracts)
- `tests/metamorphic/test_platform_metamorphic.py` (metamorphic & `python -O` guard tests)
- `tests/migration/test_migration_integrity.py` (7-package consolidation & namespace preservation)
- `tests/workflow/test_end_to_end_study_and_cli.py` (CLI & synthetic end-to-end study)
- `tests/documentation/` (DOC-001–DOC-025 links, catalogs, versions, CLI/API/invariant consistency)
