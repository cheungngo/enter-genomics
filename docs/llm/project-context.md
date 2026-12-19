---
document_id: LLM-CTX-001
title: Compact Project Context for LLMs
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - llm
  - context
  - summary
---
# Compact Project Context

ENTER-Genomics (`0.1.0`, `ENTER-SIS 3.0`) is a Python `>=3.11` monorepo consolidating seven computational genomics engines (`enter-core 2.1.0`, `enter-ldsc 3.0.0`, `enter-magma 3.0.0`, `enter-twas 3.1.0`, `enter-coloc 3.1.0`, `enter-mr 1.0.0`, `cgr-enter 8.1.0`) under root namespace `enter_genomics` and CLI `enter-genomics`. Core guarantees: `BAR_INCREMENT = 0`, `MISS != 0.0`, fail-closed empirical manifests, seven coordinated ledgers (`L1`–`L7`), Platform Gates `A`–`P`, `ADR-005` experimental quarantine, and active guards under `python -O`.

## External scientific validation context

ENTER-Genomics is evaluated externally by `cheungngo/enter-validate` (v2.0.0 @ `4d9f5b2ef2`, 20 preregistered studies, 16 gates, 36 governance challenges). Current documentation snapshot status is `TARGET_REVISION_UNVERIFIED` with `BAR_INCREMENT = 0`. Never claim blanket engine validation, empirical completion from preflight artifacts, or clinical validity. See [docs/validation/validation-status.md](../validation/validation-status.md).
