---
document_id: REPRO-REP-001
title: Numerical Replay
document_type: reproducibility
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - replay
  - determinism
---
# Numerical Replay

Run `enter-genomics replay <bundle_dir> --out <replay_dir>` (`workflow/engine.py:replay_bundle`) to re-execute a frozen study plan deterministically and verify reproducible outputs.
