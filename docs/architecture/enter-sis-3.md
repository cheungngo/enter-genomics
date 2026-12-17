---
document_id: ARCH-SIS3-001
title: ENTER-SIS 3.0 Specification
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - enter-sis-3
  - contracts
  - specification
---
# ENTER-SIS 3.0 Interface Architecture

ENTER-SIS 3.0 (`ENTER_SIS_VERSION = "3.0"`) defines six canonical contract layers in `src/enter_genomics/contracts/`:
- **SIS-301 (`missingness.py`):** `Lifted[T]`, `MissingReason` (16 enum members), `MissingWitness`, `MissingnessViolationError`.
- **SIS-302 / SIS-303 (`variants.py`):** `CanonicalVariant`, `VariantUniverse`, `MatrixKind`, `MatrixCertificate`.
- **SIS-306 / SIS-307 (`results.py`):** Immutable `ScientificResultV3` with recursive freezing (`freeze_value`), `Uncertainty`, `ObservationState`, `IdentificationState`, `ValidationState`, `ImplementationKind`, and `ImplementationAvailability`.
- **SIS-308 (`exchanges.py`):** Typed cross-engine exchange records.
