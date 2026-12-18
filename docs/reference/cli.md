---
document_id: REF-CLI-001
title: ENTER-Genomics CLI Reference
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - cli
  - commands
  - enter-genomics
related_documents:
  - README.md
  - docs/catalog/cli.json
  - src/enter_genomics/cli/main.py
---

# ENTER-Genomics CLI Reference

This reference is generated directly from `enter_genomics.cli.main.build_parser()` via `tools/documentation/generate_cli_reference.py`.

## Command inventory

| Command ID | Command | Arguments / Options | Source |
|---|---|---|---|
| `CLI-VERSION` | `enter-genomics version` | `(none)` | `src/enter_genomics/cli/main.py` |
| `CLI-DOCTOR` | `enter-genomics doctor` | `--json, --full, --strict` | `src/enter_genomics/cli/main.py` |
| `CLI-CAPABILITIES` | `enter-genomics capabilities` | `(none)` | `src/enter_genomics/cli/main.py` |
| `CLI-REGISTRY` | `enter-genomics registry` | `action` | `src/enter_genomics/cli/main.py` |
| `CLI-VALIDATE` | `enter-genomics validate` | `manifest` | `src/enter_genomics/cli/main.py` |
| `CLI-PLAN` | `enter-genomics plan` | `manifest` | `src/enter_genomics/cli/main.py` |
| `CLI-RUN` | `enter-genomics run` | `manifest, --out` | `src/enter_genomics/cli/main.py` |
| `CLI-VERIFY_LEDGER` | `enter-genomics verify-ledger` | `bundle_dir` | `src/enter_genomics/cli/main.py` |
| `CLI-VERIFY_GATES` | `enter-genomics verify-gates` | `--all, --strict, --profile` | `src/enter_genomics/cli/main.py` |
| `CLI-LINT_AST` | `enter-genomics lint-ast` | `target` | `src/enter_genomics/cli/main.py` |
| `CLI-LINT_CLAIMS` | `enter-genomics lint-claims` | `manuscript` | `src/enter_genomics/cli/main.py` |
| `CLI-REPORT` | `enter-genomics report` | `bundle_dir, --mode, --offline` | `src/enter_genomics/cli/main.py` |
| `CLI-REPLAY` | `enter-genomics replay` | `bundle_dir, --out` | `src/enter_genomics/cli/main.py` |
| `CLI-DATA` | `enter-genomics data` | `action, manifest` | `src/enter_genomics/cli/main.py` |
| `CLI-BENCHMARK` | `enter-genomics benchmark` | `--profile, --studies, --mode` | `src/enter_genomics/cli/main.py` |
| `CLI-RESEARCH` | `enter-genomics research` | `action, research_id, --all` | `src/enter_genomics/cli/main.py` |
| `CLI-ATLAS` | `enter-genomics atlas` | `action, target, --mode, --offline` | `src/enter_genomics/cli/main.py` |
| `CLI-SHIELD` | `enter-genomics shield` | `action, target, --mode, --offline` | `src/enter_genomics/cli/main.py` |
| `CLI-RESOLVE` | `enter-genomics resolve` | `action, target, --mode, --offline` | `src/enter_genomics/cli/main.py` |
| `CLI-EVIDENCE` | `enter-genomics evidence` | `action, evidence_file` | `src/enter_genomics/cli/main.py` |
| `CLI-DISCRIMINATE` | `enter-genomics discriminate` | `action` | `src/enter_genomics/cli/main.py` |
| `CLI-ALGORITHMS` | `enter-genomics algorithms` | `action` | `src/enter_genomics/cli/main.py` |
| `CLI-WORKSPACE` | `enter-genomics workspace` | `action` | `src/enter_genomics/cli/main.py` |
| `CLI-FORMAL` | `enter-genomics formal` | `action` | `src/enter_genomics/cli/main.py` |

## CLI-VERSION — `enter-genomics version`

- **Command ID:** `CLI-VERSION`
- **Syntax:** `enter-genomics version`
- **Source:** `src/enter_genomics/cli/main.py`

Takes no command-specific arguments or options.

## CLI-DOCTOR — `enter-genomics doctor`

- **Command ID:** `CLI-DOCTOR`
- **Syntax:** `enter-genomics doctor`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `as_json` | `--json` | `False` | `False` | `—` |
| `full` | `--full` | `False` | `False` | `—` |
| `strict` | `--strict` | `False` | `False` | `—` |

## CLI-CAPABILITIES — `enter-genomics capabilities`

- **Command ID:** `CLI-CAPABILITIES`
- **Syntax:** `enter-genomics capabilities`
- **Source:** `src/enter_genomics/cli/main.py`

Takes no command-specific arguments or options.

## CLI-REGISTRY — `enter-genomics registry`

- **Command ID:** `CLI-REGISTRY`
- **Syntax:** `enter-genomics registry`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `list, verify` |

## CLI-VALIDATE — `enter-genomics validate`

- **Command ID:** `CLI-VALIDATE`
- **Syntax:** `enter-genomics validate`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `manifest` | `(positional)` | `True` | `None` | `—` |

## CLI-PLAN — `enter-genomics plan`

- **Command ID:** `CLI-PLAN`
- **Syntax:** `enter-genomics plan`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `manifest` | `(positional)` | `True` | `None` | `—` |

## CLI-RUN — `enter-genomics run`

- **Command ID:** `CLI-RUN`
- **Syntax:** `enter-genomics run`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `manifest` | `(positional)` | `True` | `None` | `—` |
| `out` | `--out` | `True` | `None` | `—` |

## CLI-VERIFY_LEDGER — `enter-genomics verify-ledger`

- **Command ID:** `CLI-VERIFY_LEDGER`
- **Syntax:** `enter-genomics verify-ledger`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `bundle_dir` | `(positional)` | `True` | `None` | `—` |

## CLI-VERIFY_GATES — `enter-genomics verify-gates`

- **Command ID:** `CLI-VERIFY_GATES`
- **Syntax:** `enter-genomics verify-gates`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `all` | `--all` | `False` | `False` | `—` |
| `strict` | `--strict` | `False` | `False` | `—` |
| `profile` | `--profile` | `False` | `integrated` | `—` |

## CLI-LINT_AST — `enter-genomics lint-ast`

- **Command ID:** `CLI-LINT_AST`
- **Syntax:** `enter-genomics lint-ast`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `target` | `(positional)` | `False` | `src` | `—` |

## CLI-LINT_CLAIMS — `enter-genomics lint-claims`

- **Command ID:** `CLI-LINT_CLAIMS`
- **Syntax:** `enter-genomics lint-claims`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `manuscript` | `(positional)` | `True` | `None` | `—` |

## CLI-REPORT — `enter-genomics report`

- **Command ID:** `CLI-REPORT`
- **Syntax:** `enter-genomics report`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `bundle_dir` | `(positional)` | `True` | `None` | `—` |
| `mode` | `--mode` | `False` | `grounded` | `grounded, develop, plain` |
| `offline` | `--offline` | `False` | `False` | `—` |

## CLI-REPLAY — `enter-genomics replay`

- **Command ID:** `CLI-REPLAY`
- **Syntax:** `enter-genomics replay`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `bundle_dir` | `(positional)` | `True` | `None` | `—` |
| `out` | `--out` | `True` | `None` | `—` |

## CLI-DATA — `enter-genomics data`

- **Command ID:** `CLI-DATA`
- **Syntax:** `enter-genomics data`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `verify` |
| `manifest` | `(positional)` | `True` | `None` | `—` |

## CLI-BENCHMARK — `enter-genomics benchmark`

- **Command ID:** `CLI-BENCHMARK`
- **Syntax:** `enter-genomics benchmark`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `profile` | `--profile` | `False` | `smoke` | `smoke, analytical, 103e` |
| `studies` | `--studies` | `False` | `A,B,C,D,E,F,G` | `—` |
| `mode` | `--mode` | `False` | `harmonized` | `historical, harmonized, upgraded` |

## CLI-RESEARCH — `enter-genomics research`

- **Command ID:** `CLI-RESEARCH`
- **Syntax:** `enter-genomics research`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `list, inspect, status, lineage, obligations, verify` |
| `research_id` | `(positional)` | `False` | `None` | `—` |
| `verify_all` | `--all` | `False` | `False` | `—` |

## CLI-ATLAS — `enter-genomics atlas`

- **Command ID:** `CLI-ATLAS`
- **Syntax:** `enter-genomics atlas`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect, validate, audit-observations, audit-geometry, audit-boundaries, audit-registration, audit-coverage, audit-dependence, audit-annotations, audit-independence, compare, verify, report` |
| `target` | `(positional)` | `False` | `None` | `—` |
| `mode` | `--mode` | `False` | `grounded` | `grounded, plain` |
| `offline` | `--offline` | `False` | `False` | `—` |

## CLI-SHIELD — `enter-genomics shield`

- **Command ID:** `CLI-SHIELD`
- **Syntax:** `enter-genomics shield`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect, validate, audit-representation, audit-matrix, audit-orientation, audit-boundaries, audit-reference, audit-dependence, audit-network, audit-transfer, audit-independence, compare, verify, report` |
| `target` | `(positional)` | `False` | `None` | `—` |
| `mode` | `--mode` | `False` | `grounded` | `grounded, plain` |
| `offline` | `--offline` | `False` | `False` | `—` |

## CLI-RESOLVE — `enter-genomics resolve`

- **Command ID:** `CLI-RESOLVE`
- **Syntax:** `enter-genomics resolve`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect, validate, compare, verify, report` |
| `target` | `(positional)` | `False` | `None` | `—` |
| `mode` | `--mode` | `False` | `grounded` | `grounded, plain` |
| `offline` | `--offline` | `False` | `False` | `—` |

## CLI-EVIDENCE — `enter-genomics evidence`

- **Command ID:** `CLI-EVIDENCE`
- **Syntax:** `enter-genomics evidence`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect-resolution, inspect-equivalence, inspect-missingness, inspect-identification` |
| `evidence_file` | `(positional)` | `True` | `None` | `—` |

## CLI-DISCRIMINATE — `enter-genomics discriminate`

- **Command ID:** `CLI-DISCRIMINATE`
- **Syntax:** `enter-genomics discriminate`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect, verify, errata` |

## CLI-ALGORITHMS — `enter-genomics algorithms`

- **Command ID:** `CLI-ALGORITHMS`
- **Syntax:** `enter-genomics algorithms`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `list, status` |

## CLI-WORKSPACE — `enter-genomics workspace`

- **Command ID:** `CLI-WORKSPACE`
- **Syntax:** `enter-genomics workspace`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `inspect, test` |

## CLI-FORMAL — `enter-genomics formal`

- **Command ID:** `CLI-FORMAL`
- **Syntax:** `enter-genomics formal`
- **Source:** `src/enter_genomics/cli/main.py`

| Parameter | Option flags | Required | Default | Choices |
|---|---|---|---|---|
| `action` | `(positional)` | `True` | `None` | `status` |
