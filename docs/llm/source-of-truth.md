---
document_id: LLM-SOT-001
title: Source-of-Truth Authority Matrix
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - source-of-truth
  - authority
  - conflicts
---
# Source-of-Truth Authority Matrix

| Question | Primary authority | Secondary authority |
|---|---|---|
| Package version | `pyproject.toml` / `compatibility.toml` | `docs/catalog/packages.json` |
| CLI commands & flags | `src/enter_genomics/cli/main.py` | `docs/catalog/cli.json` |
| Public Python signatures | Live source `__all__` & definitions | `docs/catalog/public-api.json` |
| Scientific contracts | `src/enter_genomics/contracts/` | `docs/architecture/enter-sis-3.md` |
| Governance policy | `src/enter_genomics/governance/` & `registries/` | `docs/governance/` |
| Executed test status | Live test execution output | `tests/` definitions |
| Scientific validation | Reviewed external empirical evidence | `docs/implementation-status.md` |

When sources conflict, state both the documented intent and observed code behavior separately rather than silently guessing.
