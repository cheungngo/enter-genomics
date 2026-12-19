---
document_id: DOC-VAL-019
title: "Validation Reproducibility Workflows"
document_type: validation-guide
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
# Validation Reproducibility Workflows

## Workflow A — Verify ENTER-Genomics software (target software verification only)

```bash
enter-genomics doctor
enter-genomics registry verify
enter-genomics verify-gates --all
pytest tests/
python -O -m pytest tests/
```

Workflow A verifies target software contracts and documentation guards; it does **not** constitute external empirical scientific validation.

## Workflow B — Inspect ENTER-VALIDATE at pinned revisions

```bash
git clone https://github.com/cheungngo/enter-genomics.git
git clone https://github.com/cheungngo/enter-validate.git

git -C enter-genomics checkout --detach "$TARGET_SHA"
git -C enter-validate checkout --detach "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
```

Install editable workspace packages resolved against `$TARGET_SHA`, then install `enter-validate`:

```bash
cd enter-genomics
python -m pip install -e . \
  -e packages/enter-core -e packages/enter-ldsc -e packages/enter-magma \
  -e packages/enter-twas -e packages/enter-coloc -e packages/enter-mr \
  -e packages/cgr-enter -e packages/enter-fmap -e packages/enter-prs

cd ../enter-validate
python -m pip install -e ".[dev]"

enter-validate doctor
enter-validate registry verify
enter-validate studies audit --all
enter-validate run EV-404 --profile governance
enter-validate run EV-103 --profile reference
enter-validate release-audit
```

## Workflow C — Empirical scientific reproduction

1. Select a frozen protocol and verify distinct `target_commit` and `validator_commit` SHAs.
2. Acquire eligible public datasets and verify all SHA-256 checksums (`VAL-01`, `VAL-02`).
3. Audit cohort overlap (`VAL-09`) and comparator versions (`VAL-05`).
4. Execute the study-specific empirical runner (currently `BLOCKED_CAPABILITY` where only preflight artifacts are emitted—empirical preflight never satisfies empirical completion, `VALDOC-INV-018`).
5. Evaluate preregistered acceptance criteria, verify evidence bundles, perform independent reproduction (`VAL-16`), and import the verified snapshot via `python tools/validation_docs/import_snapshot.py`.

