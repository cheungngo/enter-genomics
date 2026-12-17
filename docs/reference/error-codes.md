---
document_id: REF-ERR-001
title: Error and Refusal Semantics
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - errors
  - exceptions
  - refusal
---
# Error and Refusal Semantics

| Exception class | Module | Trigger condition |
|---|---|---|
| `CapabilityUnavailableError` | `enter_genomics.api.facades` | Accessing a lazy facade for an uninstalled domain engine |
| `MissingnessViolationError` | `enter_genomics.contracts.missingness` | Calling `Lifted.observed(None)`, unwrapping a missing `Lifted`, or coercing missing to `float`/`int`/`bool` |
| `ManifestValidationError` | `enter_genomics.workflow.manifest` | Invalid manifest schema, `experimental_promotion=true`, missing empirical paths, or missing PyYAML for `.yaml` |
| `GovernancePromotionError` | `enter_genomics.governance.policy` | Attempting to promote `bar_increment != 0`, `ADR-005` experimental, or `MISSING`/`FAILED`/`UNAVAILABLE` results |
