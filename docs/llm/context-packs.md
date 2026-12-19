---
document_id: LLM-PACKS-001
title: Curated LLM Context Packs
document_type: llm_guide
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - context-packs
  - tokens
  - llm
---
# Curated LLM Context Packs

Machine-readable manifest: `docs/catalog/context-packs.json`.

- **Pack A — Minimal understanding (2k–4k tokens):** `llms.txt`, `docs/llm/project-context.md`, `docs/implementation-status.md`, `docs/known-limitations.md`
- **Pack B — Software development (5k–10k tokens):** `AGENTS.md`, `CONTRIBUTING.md`, `docs/architecture/overview.md`, `docs/architecture/repository-map.md`, `docs/development/coding-conventions.md`, `docs/development/testing.md`, `docs/governance/scientific-invariants.md`
- **Pack C — Debugging (4k–8k tokens):** `docs/llm/debugging-context.md`, `docs/architecture/execution-lifecycle.md`, `docs/reference/error-codes.md`, `docs/reference/status-codes.md`, `docs/development/debugging.md`, `docs/development/testing.md`, `docs/known-limitations.md`
- **Pack D — Governance & interpretation (5k–10k tokens):** `docs/governance/overview.md`, `docs/governance/scientific-invariants.md`, `docs/governance/evidence-model.md`, `docs/governance/claims-policy.md`, `docs/governance/interpretation-boundaries.md`, `docs/governance/experimental-quarantine.md`, `docs/governance/seven-ledgers.md`
- **Pack E — Package maintenance (4k–8k tokens):** `AGENTS.md`, `docs/architecture/package-boundaries.md`, `docs/architecture/compatibility.md`, `docs/development/package-maintenance.md`, `docs/engines/index.md`
- **Pack F — Documentation authoring (4k–8k tokens):** `README.md`, `docs/documentation-policy.md`, `docs/llm/source-of-truth.md`, `docs/development/documentation.md`, `docs/catalog/documentation.json`

## ENTER-DOCS 2.0 Validation Context Packs (Packs G–L)

| Pack | Purpose | Primary files |
|---|---|---|
| Pack G (`pack_g_validation_architecture`) | ENTER-VALIDATE programme architecture | `validation.lock.toml`, `docs/architecture/validation-integration.md`, `docs/validation/index.md`, `validation-dimensions.md`, `evidence-hierarchy.md`, `validation-gates.md` |
| Pack H (`pack_h_validation_evidence`) | Current validation evidence and limitations | `docs/validation/validation-status.md`, `unresolved-obligations.md`, `docs/evidence/negative-results.md`, `docs/catalog/validation-snapshot.json` |
| Pack I (`pack_i_engine_validation`) | Engine-level validation evidence | `docs/engines/index.md`, `docs/evidence/capability-evidence-matrix.md`, `docs/catalog/capability-evidence.json`, `engines-to-studies.md` |
| Pack J (`pack_j_identification`) | Statistical identification and interpretation | `docs/science/identification.md`, `docs/evidence/claim-evidence-matrix.md`, `interpretation-boundaries.md`, `evidence-independence.md` |
| Pack K (`pack_k_provenance`) | Validation provenance and revision compatibility | `validation.lock.toml`, `revision-compatibility.md`, `validation-provenance.md`, `docs/releases/0.4.0/validation-status.md` |
| Pack L (`pack_l_publication_review`) | Scientific publication and claim review | `AGENTS.md`, `docs/scientific-status.md`, `docs/evidence-summary.md`, `claim-evidence-matrix.md`, `validation-readiness.md`, `benchmark-taxonomy.md` |
