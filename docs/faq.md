---
document_id: DOC-FAQ-001
title: Frequently Asked Questions
document_type: guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - faq
  - questions
  - usage
---
# Frequently Asked Questions

## Is ENTER-Genomics itself one of the seven scientific engines?
No. `ENTER-Genomics` (`src/enter_genomics/`) is the unified orchestration, contract, governance, and reporting platform that consolidates the seven scientific engines under `packages/`.

## Does passing the synthetic demo validate scientific findings?
No (`LIM-001`). `studies/synthetic_end_to_end/study.json` has `mode: "synthetic_validation"` and tests software orchestration, SHA-256 checksums, and offline Companion generation only.

## Can I still import `enter_core`, `enter_twas`, or `cgr_enter` directly?
Yes. All seven legacy Python namespaces remain directly importable alongside `enter_genomics`.

## Why does accessing a missing `Lifted` value raise an exception instead of returning `0.0`?
By standing invariant `INV-002` (`MISS != 0.0`), missing scientific quantities must never silently coerce to zero. Always check `.is_missing` or inspect `.witness`.
