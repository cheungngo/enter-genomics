---
document_id: DOC-ENG-SPATIAL
title: ENTER-SPATIAL Engine Guide
document_type: engine_guide
component: enter-spatial
component_id: ENG-SPATIAL
status: active
---

# ENTER-SPATIAL (`enter_spatial`, v0.1.0)

`enter-spatial` provides spatial transcriptomics coverage auditing, competing spatial null models, and donor-matched neuropathology bridges under ENTER-SIS 4.0 (`BAR_INCREMENT = 0`).

## Key Capabilities

- **Spatial Coverage & Typed Absence (`SpatialCoverageCertificate`, `classify_spatial_feature_status`)**: Explicitly distinguishes `ASSAY_NOT_MEASURED`, `FEATURE_NOT_IN_PANEL`, `LAYER_NOT_ANNOTATED`, `CELL_EXCLUDED_BY_QC`, `TRUE_ZERO_EXPRESSION`, and `BELOW_DETECTION_LIMIT`.
- **Competing Spatial Null Models (`layer_restricted_permutation_test`, `minimum_empirical_p`)**: Permutes strictly within anatomical cortical layers to prevent cross-layer toroidal artifacts and reports exact empirical resolution $P_{\min} = 1 / (B + 1)$ across configurable permutation budgets (`smoke=99`, `exploratory=999`, `principal=4999`, `high_resolution=9999`).
- **Neuropathology Bridge (`audit_neuropathology_bridge`)**: Normalizes donor identifiers across expression and pathology metadata and flags circularity whenever pathology measurements contributed to CPS construction.
