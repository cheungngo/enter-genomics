# Contributing to ENTER-Genomics

Every pull request must preserve the scientific and reproducibility invariants of ENTER-SIS 3.0.

## Mandatory Pull Request Rules

1. **Never fix a failing test by weakening a scientific invariant.**
2. Every confirmed defect must receive a regression test under `tests/regression/`.
3. Do not replace missing results with fabricated defaults (`MISS != 0.0`).
4. Do not silently change the meaning of an existing method or result.
5. Unsupported functionality (including unreviewed empirical orchestration) must remain explicitly unsupported and fail closed.
6. Do not mark an unexecuted check or gate as `PASSED`.
7. Preserve the visible distinction between synthetic demonstration and empirically verified functionality.
8. Do not change public APIs without compatibility documentation and regression tests.
9. Preserve legacy namespaces (`enter_core`, `enter_ldsc`, `enter_magma`, `enter_twas`, `enter_coloc`, `enter_mr`, `cgr_enter`) unless a formal deprecation process is followed.
10. Do not introduce numerical or scientific behavior changes without appropriate independent review.
11. Do not modify historical baseline artifacts simply to make comparisons pass.
12. Prefer small, independently reviewable pull requests.
13. Record consequential architecture decisions in ADRs under `docs/adr/`.
14. Require executed evidence artifacts for every release-readiness assertion (`Gate P`).
15. Keep reporting (`companion.py`) strictly subordinate to verified source bundle artifacts—never mutate an immutable bundle during report regeneration.
