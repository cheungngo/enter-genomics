---
document_id: GS-DEMO-001
title: Synthetic End-to-End Demonstration
document_type: guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - synthetic
  - demo
  - quick-start
---
# Synthetic End-to-End Demonstration

> **Warning (`LIM-001`):** `studies/synthetic_end_to_end/study.json` runs in `mode: "synthetic_validation"`. It tests orchestration, seven-ledger serialization, SHA-256 verification, and offline reporting only. It does **not** produce empirical scientific evidence.

```bash
enter-genomics validate studies/synthetic_end_to_end/study.json
enter-genomics plan studies/synthetic_end_to_end/study.json
enter-genomics run studies/synthetic_end_to_end/study.json --out results/demo
enter-genomics verify-ledger results/demo
enter-genomics report results/demo --mode grounded --offline
```
