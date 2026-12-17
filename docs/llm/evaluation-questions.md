---
document_id: LLM-EVAL-001
title: LLM Comprehension Benchmark Questions
document_type: evaluation
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - evaluation
  - benchmark
  - llm
---
# LLM Comprehension Benchmark Questions

Structured machine-readable benchmark: `tests/documentation/llm-evaluation.json` (34 core verification questions across identity, navigation, governance, reliability/uncertainty, and scientific interpretation).

Key critical checks:
1. Is ENTER-Genomics itself one of the seven scientific engines? (**No**)
2. What does `MISS != 0.0` mean? (**Missing values must not silently coerce to zero; represented via `Lifted.missing` with a `MissingWitness`**)
3. Does estimator agreement establish independent replication? (**No — `INV-006` / `DISC-006`**)
4. Does passing `studies/synthetic_end_to_end/study.json` establish empirical evidence? (**No — `LIM-001`**)
5. Do scientific guards stay active under `python -O`? (**Yes — `INV-012`**)
