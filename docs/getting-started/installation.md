---
document_id: GS-INST-001
title: Installation Guide
document_type: guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - installation
  - pip
  - uv
  - extras
---
# Installation Guide

## Prerequisites
- Python `>=3.11` (declared in `pyproject.toml`)
- Core runtime dependencies: `numpy>=1.24`, `scipy>=1.10`

## Editable workspace install (recommended)

```bash
pip install -e .   -e packages/enter-core -e packages/enter-ldsc -e packages/enter-magma   -e packages/enter-twas -e packages/enter-coloc -e packages/enter-mr   -e packages/cgr-enter
```

Or with `uv`:

```bash
uv sync --all-packages
```

## Optional dependency profiles (`pyproject.toml`)
`core`, `ldsc`, `magma`, `twas`, `coloc`, `mr`, `cgr`, `gwas`, `molecular`, `causal`, `multimodal`, `all`, `dev`.

## Verification

```bash
enter-genomics doctor
enter-genomics registry verify
```
