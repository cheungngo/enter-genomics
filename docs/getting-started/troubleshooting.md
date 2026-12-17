---
document_id: GS-TROUBLE-001
title: Troubleshooting
document_type: guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - troubleshooting
  - errors
  - debugging
---
# Troubleshooting

- **`CapabilityUnavailableError`:** Install the missing optional engine package (e.g., `pip install -e packages/enter-ldsc`) or run `uv sync --all-packages`.
- **`ManifestValidationError: PyYAML is required`:** Either use `.json` manifests or install `pyyaml` (`pip install -e ".[dev]"`).
- **`Empirical dataset path does not exist`:** Expected fail-closed behavior (`INV-003`). Provide the real empirical dataset path; silent synthetic fallback is prohibited.
- **`GovernancePromotionError`:** Triggered when attempting to promote an `ADR-005` experimental result, a `MISSING`/`FAILED` result, or any object with `bar_increment != 0`.
