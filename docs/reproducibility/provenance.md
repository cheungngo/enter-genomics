---
document_id: REPRO-PROV-001
title: Provenance Specification
document_type: reproducibility
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-009
keywords:
  - provenance
  - digests
  - versions
---
# Provenance Specification

Every study bundle records the normalized manifest, SHA-256 `plan_digest`, platform and engine versions, deterministic named RNG stream seeds (`workflow/rng.py`), and content-addressed cache keys (`workflow/cache.py`).
