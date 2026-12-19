---
document_id: DOC-VAL-015
title: "Public Data Eligibility Policy"
document_type: validation-policy
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - enter-validate
  - scientific-governance
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Public Data Eligibility Policy

ENTER-VALIDATE enforces strict public-data-only eligibility (`VAL-01`, `VAL-02`, `VAL-03`):

- Controlled-access or restricted individual-level data are prohibited (`VALDOC-INV-014`).
- Synthetic genomic data are prohibited as substitutes for empirical genomic validation (`VAL-03`).
- Every dataset requires verified content checksums and frozen accession provenance.

## Registered public datasets (`enter-validate@4d9f5b2ef2`)

| ID | Code | Dataset | Genome build | Access tier |
|---|---|---|---|---|
| `D01` | `1000G_PHASE3` | 1000 Genomes Phase 3 | `GRCh37_and_GRCh38_liftover` | `open_access` |
| `D02` | `1000G_30X` | 1000 Genomes 30x High-Coverage GRCh38 | `GRCh38` | `open_access` |
| `D03` | `GEUVADIS` | GEUVADIS (eQTL Catalogue QTS000013) | `GRCh38` | `open_access` |
| `D04` | `EQTL_CATALOGUE_R8` | eQTL Catalogue Release 8 | `GRCh38` | `public_summary_statistics` |
| `D05` | `EQTL_CATALOGUE_FINEMAP` | eQTL Catalogue Fine-Mapping (SuSiE) | `GRCh38` | `public_summary_statistics` |
| `D06` | `GTEX_V8_PUBLIC_SUMSTATS` | GTEx v8 Public Summary Statistics | `GRCh38` | `public_summary_statistics` |
| `D07` | `GWAS_CATALOG_SUMSTATS` | NHGRI-EBI GWAS Catalog Summary Statistics | `GRCh38` | `public_summary_statistics` |
| `D08` | `PGS_CATALOG_SCORES` | PGS Catalog Published Polygenic Score Weights | `GRCh38` | `public_summary_statistics` |
| `D09` | `PGS_CATALOG_EVALUATIONS` | PGS Catalog Evaluation Metadata | `GRCh38` | `public_metadata` |
| `D10` | `GWAS_CATALOG_HARMONISATION` | Public GWAS Catalog Harmonisation Metadata | `GRCh38` | `public_metadata` |

