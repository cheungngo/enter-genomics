---
document_id: DEV-DOC-001
title: Documentation Maintenance Workflow
document_type: development
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - documentation
  - catalog
  - ci
---
# Documentation Maintenance Workflow

Regenerate derived artifacts and verify zero drift after any public interface change:

```bash
python tools/documentation/build_catalog.py
python tools/documentation/generate_cli_reference.py
python tools/documentation/generate_api_reference.py
python tools/documentation/generate_context_packs.py
python tools/documentation/generate_retrieval_index.py
python tools/documentation/generate_llms_txt.py
python tools/documentation/generate_llms_full.py
python tools/documentation/validate_documentation.py
python tools/documentation/validate_examples.py
python tools/documentation/check_documentation_drift.py
```
