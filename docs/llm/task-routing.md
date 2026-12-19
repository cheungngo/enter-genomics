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

## External scientific validation routing

| User question | Required documentation |
|---|---|
| Is ENTER-MR validated? | [ENTER-MR card](../validation/engines/enter-mr.md) and [validation status](../validation/validation-status.md) |
| Does ENTER-COLOC establish causality? | [ENTER-COLOC card](../validation/engines/enter-coloc.md) and [interpretation boundaries](../validation/interpretation-boundaries.md) |
| Have all validation studies passed? | [Validation status dashboard](../validation/validation-status.md) |
| Is ENTER-PRS clinically validated? | [ENTER-PRS card](../validation/engines/enter-prs.md) and [validation limitations](../validation/validation-limitations.md) |
| What was observed in the pilot? | [Historical pilot report](../validation/reports/historical-pilot.md) |
| Which methods remain experimental? | [Research to validation crosswalk](../validation/crosswalks/research-to-validation.md) |
| Can I reproduce a validation study? | [Reproducibility guide](../validation/reproducibility.md) |
| What has failed validation? | [Negative findings](../validation/reports/negative-findings.md) |
| What should be validated next? | [Unresolved obligations](../validation/reports/unresolved-obligations.md) |
