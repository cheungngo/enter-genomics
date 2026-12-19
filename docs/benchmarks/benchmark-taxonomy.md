---
document_id: DOC-BENCH-001
title: Benchmark and Validation Study Taxonomy
document_type: benchmark-policy
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - benchmarks
  - taxonomy
  - synthetic-demo
  - enter-validate
related_documents:
  - docs/validation/index.md
  - docs/getting-started/synthetic-demo.md
---
# Benchmark and Validation Study Taxonomy

Benchmark discovery, benchmark execution, and empirical validation are distinct achievements. A benchmark artifact qualifies as validation evidence only when it carries a preregistered scientific endpoint, a verified target revision, eligible public dataset provenance, acceptance criteria, and an explicit adjudication.

| Benchmark family | Primary purpose | Empirical validation implication |
|---|---|---|
| Synthetic end-to-end (`studies/synthetic_end_to_end/`) | Software orchestration and ledger wiring verification | **None independently** (excluded from ENTER-VALIDATE empirical programme) |
| Software unit & integration tests (`tests/`) | Prevent code and schema regressions | **None independently** |
| Metamorphic tests (`tests/metamorphic/`) | Verify mathematical invariants and `-O` mode safety | Limited to tested algebraic properties |
| Study 103E & 25 regression scenarios (`benchmarks/studies/103e/`) | Reproduction, harmonisation, and integrity regression checks | Does not establish platform-wide empirical validation |
| Study 083 longevity benchmarks | Declarative cross-engine benchmark family | Depends on actual executed empirical artifacts |
| Abstract research studies (`ENTER-RESOLVE`, `ENTER-SHIELD`, Rev 1) | Experimental mathematical verification (`ADR-005`) | Not empirical genomic validation |
| ENTER-VALIDATE `EV-101`–`EV-404` | Preregistered, falsification-first scientific validation | Study-, capability-, and revision-specific |
