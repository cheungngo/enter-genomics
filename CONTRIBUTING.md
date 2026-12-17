# Contributing to ENTER-Genomics

1. Preserve all standing scientific invariants (`BAR_INCREMENT = 0`, `MISS != 0.0`, no silent synthetic fallback, no unrecorded fallback).
2. Never use bare `assert` statements for scientific guards; all guards must pass under `python -O`.
3. Changes to shared kernels in `packages/enter-core` or `src/enter_genomics/contracts` require running platform contract and metamorphic tests (`pytest tests/`).
4. Reference issue IDs using `EG-*` for platform work or historical prefixes (`EC-*`, `LDSC-*`, `MAG-*`, `TW-*`, `COLOC-*`, `MR-*`, `CGR-*`).
