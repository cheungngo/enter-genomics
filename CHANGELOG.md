# Changelog

## 0.1.1 — 2026-12-17 (Correctness, Integrity & Reproducibility Hardening)

Resolved all 12 P0/P1 defects (BUG-001 through BUG-012) and added 30 mandatory regression tests (`REG-001`–`REG-030`):

- **BUG-001**: Enforced mandatory explicit execution modes (`synthetic_validation` vs `empirical`); empirical orchestration is explicitly refused (`ExecutionRefusedError`) pending independent engine review with zero silent synthetic fallback.
- **BUG-002**: Replaced ad-hoc manifest checks with a 7-stage validator returning structured `EG_MANIFEST_*` error objects, rejecting unknown keys, unknown engines, all-disabled analysis blocks, missing modes, and invalid types.
- **BUG-003**: Made `FrozenExecutionPlan` deeply immutable via `MappingProxyType` and `tuple`, with canonical `sha256-v1` digest verification prior to execution.
- **BUG-004**: Replaced auto-elevated `OBSERVED`/`SUPPORTED_WITHIN_MODEL` states with conservative, mode-honest evidence axes (`SYNTHETIC_FIXTURE`, `SYNTHETIC_NOT_EMPIRICAL`, `NOT_EVALUATED`) while preserving `BAR_INCREMENT = 0`.
- **BUG-005**: Separated `config_digest` from `artifact_content_digest` and explicit `provenance_status` in L1 Data Ledger.
- **BUG-006**: Added formal `TaskStateManager` enforcing valid DAG state transitions, mandatory execution witnesses, and automatic `BLOCKED` propagation on upstream failure.
- **BUG-007**: Upgraded `verify_bundle()` to layered V1–V10 verification distinguishing `VALID`, `INVALID`, `INCOMPLETE`, and `INCOMPATIBLE`.
- **BUG-008**: Made `replay_bundle()` require source verification and `plan_digest` agreement before classifying `EXACT_MATCH` (`R5`).
- **BUG-009**: Connected Release Gates A–P to real executed evidence artifacts (`--evidence` / `--bundle`), forbidding `executed=False` or missing-artifact passes.
- **BUG-010**: Separated benchmark discovery (`list`, `inspect`) from measured execution (`run`, `verify`) with runtime and peak-memory telemetry.
- **BUG-011**: Implemented centralized exception hierarchy (`errors.py`) and consistent CLI exit codes (`0`–`9`).
- **BUG-012**: Made finalized bundles immutable; `enter-genomics report` writes regenerated Companion HTML to `derived/reports/` with mandatory **SYNTHETIC VALIDATION** banners.

## 0.1.0 — 2026-12-16

- Initial unified ENTER-SIS 3.0 monorepo consolidating all seven ENTER packages.
