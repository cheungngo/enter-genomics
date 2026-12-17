---
document_id: ARCH-LIFE-001
title: Execution Lifecycle
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - lifecycle
  - workflow
  - execution
---
# Execution Lifecycle

1. **Configuration:** Load Study Manifest v1 (`load_manifest`).
2. **Validation:** Check schema, genome build, enabled engines, `ADR-005` policy, and empirical paths (`validate_manifest`).
3. **Planning:** Compile immutable `FrozenExecutionPlan` and SHA-256 `plan_digest` (`compile_plan`).
4. **Execution:** Run deterministic DAG tasks with named RNG streams and content-addressed cache keys (`workflow/engine.py`).
5. **Result recording:** Wrap outputs in `ScientificResultV3`.
6. **Governance evaluation:** Populate `SevenLedgerSuite` (`L1`–`L7`), evidence graph, contradictions, and Gates A–P.
7. **Verification:** Validate bundle checksums and execution witnesses (`verify-ledger`).
8. **Reporting:** Emit offline 24-section Scientific Companion HTML (`report`).
