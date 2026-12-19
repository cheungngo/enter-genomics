# Contributing to ENTER-Genomics

1. Preserve all standing scientific invariants (`BAR_INCREMENT = 0`, `MISS != 0.0`, no silent synthetic fallback, no unrecorded fallback).
2. Never use bare `assert` statements for scientific guards; all guards must pass under `python -O`.
3. Changes to shared kernels in `packages/enter-core` or `src/enter_genomics/contracts` require running platform contract and metamorphic tests (`pytest tests/`).
4. Reference issue IDs using `EG-*` for platform work or historical prefixes (`EC-*`, `LDSC-*`, `MAG-*`, `TW-*`, `COLOC-*`, `MR-*`, `CGR-*`).

## External scientific validation documentation

Changes affecting capabilities, engines, governance, or external validation snapshots must:

1. Preserve `registries/external_validation/sources.toml` and `snapshots.lock.json` provenance (never overwrite `historical_pilot_0_1_0` or drop entries in `negative_and_unresolved_findings`).
2. Regenerate machine-readable catalogs and Markdown via `python tools/validation_docs/generate_catalog.py` and `python tools/validation_docs/generate_markdown.py`.
3. Pass `python tools/validation_docs/verify_snapshot.py`, `python tools/validation_docs/audit_claims.py`, `python tools/validation_docs/check_crosswalks.py`, `pytest tests/validation_docs/`, and `python -O -m pytest tests/validation_docs/`.
