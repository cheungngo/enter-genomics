---
document_id: LLM-ROUTE-001
title: Task Routing Table
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - task-routing
  - navigation
  - llm
---
# Task Routing Table

| User request | Read first | Then inspect |
|---|---|---|
| Explain the project | `README.md` | `docs/architecture/overview.md` |
| Explain a scientific engine | `docs/engines/index.md` | `packages/<engine>/README.md` |
| Identify a supported CLI command | `docs/reference/cli.md` | `src/enter_genomics/cli/main.py` |
| Check a Python import | `docs/catalog/public-api.json` | Package `__init__.py` |
| Debug installation | `docs/getting-started/installation.md` | `pyproject.toml` |
| Investigate compatibility | `docs/architecture/compatibility.md` | `compatibility.toml` |
| Explain missingness | `docs/governance/missingness.md` | `src/enter_genomics/contracts/missingness.py` |
| Explain a governance refusal | `docs/reference/error-codes.md` | `src/enter_genomics/governance/policy.py` |
| Understand seven ledgers | `docs/governance/seven-ledgers.md` | `src/enter_genomics/evidence/ledgers.py` |
| Modify code or docs | `AGENTS.md` | `tests/` |
| Evaluate capability maturity | `docs/implementation-status.md` | `docs/catalog/capabilities.json` |
