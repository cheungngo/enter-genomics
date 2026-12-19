---
document_id: DOC-INDEX-001
title: ENTER-Genomics Documentation Index
document_type: index
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - index
  - navigation
  - documentation
related_documents:
  - README.md
  - AGENTS.md
  - llms.txt
---
# ENTER-Genomics Documentation Index

This index organizes the multi-resolution documentation system for humans and LLMs.

- **Getting started:** [Overview](getting-started/overview.md), [Installation](getting-started/installation.md), [Environment](getting-started/environment.md), [Synthetic Demo](getting-started/synthetic-demo.md), [Troubleshooting](getting-started/troubleshooting.md)
- **Architecture:** [Overview](architecture/overview.md), [Repository Map](architecture/repository-map.md), [ENTER-SIS 3.0](architecture/enter-sis-3.md), [Package Boundaries](architecture/package-boundaries.md), [Dependency Graph](architecture/dependency-graph.md), [Execution Lifecycle](architecture/execution-lifecycle.md), [Workflow States](architecture/workflow-states.md), [Capability Discovery](architecture/capability-discovery.md), [Compatibility](architecture/compatibility.md)
- **Scientific engines:** [Engine Index](engines/index.md) (`enter-core`, `enter-ldsc`, `enter-magma`, `enter-twas`, `enter-coloc`, `enter-mr`, `cgr-enter`)
- **Technical reference:** [CLI](reference/cli.md), [Python API](reference/python-api.md), [Configuration](reference/configuration.md), [Manifests](reference/manifests.md), [Schemas](reference/schemas.md), [Result Types](reference/result-types.md), [Error Codes](reference/error-codes.md), [Status Codes](reference/status-codes.md), [Registry](reference/registry.md), [Environment Variables](reference/environment-variables.md)
- **Governance:** [Overview](governance/overview.md), [Scientific Invariants](governance/scientific-invariants.md), [Evidence Model](governance/evidence-model.md), [Seven Ledgers](governance/seven-ledgers.md), [Claims Policy](governance/claims-policy.md), [Missingness](governance/missingness.md), [Evidence Independence](governance/evidence-independence.md), [Release Gates](governance/release-gates.md), [Experimental Quarantine](governance/experimental-quarantine.md), [Interpretation Boundaries](governance/interpretation-boundaries.md)
- **Reproducibility:** [Overview](reproducibility/overview.md), [Provenance](reproducibility/provenance.md), [Execution Witnesses](reproducibility/execution-witnesses.md), [Bundle Layout](reproducibility/bundle-layout.md), [Verification](reproducibility/verification.md), [Replay](reproducibility/replay.md)
- **Development:** [Setup](development/setup.md), [Coding Conventions](development/coding-conventions.md), [Debugging](development/debugging.md), [Testing](development/testing.md), [Documentation](development/documentation.md), [Dependency Management](development/dependency-management.md), [Package Maintenance](development/package-maintenance.md), [Release Process](development/release-process.md)
- **LLM guides:** [LLM Index](llm/README.md), [Project Context](llm/project-context.md), [Task Routing](llm/task-routing.md), [Source of Truth](llm/source-of-truth.md), [Common Mistakes](llm/common-mistakes.md), [Context Packs](llm/context-packs.md), [Evaluation Questions](llm/evaluation-questions.md)
- **Status & audit:** [Implementation Status](implementation-status.md), [Known Limitations](known-limitations.md), [Glossary](glossary.md), [FAQ](faq.md), [Documentation Policy](documentation-policy.md), [Baseline Audit](audit/documentation-baseline.md)

- [ENTER-SHIELD Research Initiative](research/shield/index.md) (`SHIELD-R1`–`SHIELD-R8`, `enter-prs` v0.1.0, experimental)

## Scientific validation (`ENTER-VALIDATE`)

- **Validation hub:** [Overview](validation/index.md), [Executive Summary](validation/executive-summary.md), [Validation Status Dashboard](validation/validation-status.md), [Validation Dimensions (V1–V5)](validation/validation-dimensions.md), [Validation Gates (VAL-01–VAL-16)](validation/validation-gates.md), [Studies Catalogue (EV-101–EV-404)](validation/studies/index.md), [Engine Cards](validation/engines/index.md), [Historical Pilot](validation/reports/historical-pilot.md), [Negative Findings](validation/reports/negative-findings.md), [Reproducibility](validation/reproducibility.md), [Publication Policy](validation/publication-policy.md).

## ENTER-DOCS 2.0 Evidence and Validation Navigation

- [Scientific status summary](scientific-status.md)
- [Scientific evidence summary](evidence-summary.md)
- [Capability-to-evidence matrix](evidence/capability-evidence-matrix.md)
- [Claim-to-evidence matrix](evidence/claim-evidence-matrix.md)
- [Negative & inconclusive results register](evidence/negative-results.md)
- [Validation integration architecture](architecture/validation-integration.md)
- [Statistical identification & estimands](science/identification.md)
- [Benchmark taxonomy](benchmarks/benchmark-taxonomy.md)
- [Research validation readiness](research/validation-readiness.md)
- [Cross-repository validation provenance](reproducibility/validation-provenance.md)
- [Revision compatibility rules](validation/revision-compatibility.md)
- [Unresolved validation obligations](validation/unresolved-obligations.md)
- [Release 0.4.0 validation status](releases/0.4.0/validation-status.md)
- [Documentation reconciliation audit](development/documentation-audit.md)
