---
document_id: LLM-MIST-001
title: Anti-Hallucination Guide: Common Mistakes
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - anti-hallucination
  - mistakes
  - uncertainty
---
# Common Mistakes & Anti-Hallucination Guide

| Incorrect assumption | Required correction |
|---|---|
| All 7 engines are empirically validated | Check `docs/implementation-status.md` separately |
| A synthetic demo establishes empirical evidence | `studies/synthetic_end_to_end/study.json` is `synthetic_validation` only |
| Multiple methods agreeing = independent replication | Check `independent_primary_datasets` (`INV-006`) |
| Missing value (`MISS`) means zero or no effect | Preserve `Lifted.missing` (`INV-002`) |
| Passed checksum = scientific correctness | Checksums verify artifact integrity only |
| Experimental result is promotable | Quarantined by `ADR-005` (`INV-011`) |
| Benchmark profile proves empirical run occurred | Verify actual executed benchmark artifacts |

When source files or test runs were not inspected, state that uncertainty explicitly.
