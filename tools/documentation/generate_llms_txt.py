"""Generate compact root llms.txt from verified ENTER-DOCS 2.0 documentation paths."""

from __future__ import annotations

from _common import REPO_ROOT

CONTENT = """# ENTER-Genomics

> A unified Python computational genomics research platform (`0.4.0`) integrating 11 workspace packages under ENTER-SIS 4.0, seven-ledger scientific governance, ENTER-DOCS 2.0, and external falsification-first validation through ENTER-VALIDATE (`2.0.0 @ 4d9f5b2ef2`).

## Start here

- [README](README.md): Authoritative project overview, validation status dashboard, and navigation.
- [Agent instructions](AGENTS.md): Repository working rules and 11-point validation verification protocol.
- [Project context](docs/llm/project-context.md): Compact architectural and epistemic context.
- [Documentation index](docs/index.md): Full repository documentation map.

## Scientific status

- [Scientific status](docs/scientific-status.md): Separation of software maturity and empirical validation.
- [Implementation status](docs/implementation-status.md): Multi-axis capability maturity and controlled status vocabulary.
- [Evidence summary](docs/evidence-summary.md): Capability-to-evidence traceability overview.
- [Known limitations](docs/known-limitations.md): Explicit scope limits and unresolved obligations.

## External scientific validation (ENTER-VALIDATE)

- [Validation portal](docs/validation/index.md)
- [Validation status dashboard](docs/validation/validation-status.md)
- [Validation dimensions (V1-V5)](docs/validation/validation-dimensions.md)
- [Evidence hierarchy (E0-E5)](docs/validation/evidence-hierarchy.md)
- [Validation gates (VAL-01 to VAL-16)](docs/validation/validation-gates.md)
- [Study registry (20 principal studies)](docs/validation/studies/index.md)
- [Revision compatibility rules](docs/validation/revision-compatibility.md)
- [Unresolved validation obligations](docs/validation/unresolved-obligations.md)
- [Validation lock](validation.lock.toml)

## Evidence & scientific foundations

- [Capability-to-evidence matrix](docs/evidence/capability-evidence-matrix.md)
- [Claim-to-evidence matrix](docs/evidence/claim-evidence-matrix.md)
- [Negative & inconclusive results register](docs/evidence/negative-results.md)
- [Statistical identification & estimands](docs/science/identification.md)
- [Benchmark taxonomy](docs/benchmarks/benchmark-taxonomy.md)
- [Research validation readiness (ADR-005)](docs/research/validation-readiness.md)

## Architecture

- [Architecture overview](docs/architecture/overview.md)
- [ENTER-SIS 4.0](docs/architecture/enter-sis-4.md)
- [Validation integration architecture](docs/architecture/validation-integration.md)
- [Repository map](docs/architecture/repository-map.md)
- [Execution lifecycle](docs/architecture/execution-lifecycle.md)

## Scientific packages (11 workspace packages)

- [ENTER-Core](packages/enter-core/README.md) ([Engine guide](docs/engines/enter-core.md))
- [ENTER-LDSC](packages/enter-ldsc/README.md) ([Engine guide](docs/engines/enter-ldsc.md))
- [ENTER-MAGMA](packages/enter-magma/README.md) ([Engine guide](docs/engines/enter-magma.md))
- [ENTER-TWAS](packages/enter-twas/README.md) ([Engine guide](docs/engines/enter-twas.md))
- [ENTER-COLOC](packages/enter-coloc/README.md) ([Engine guide](docs/engines/enter-coloc.md))
- [ENTER-MR](packages/enter-mr/README.md) ([Engine guide](docs/engines/enter-mr.md))
- [CGR-Enter](packages/cgr-enter/README.md) ([Engine guide](docs/engines/cgr-enter.md))
- [ENTER-FMAP (Experimental ADR-005)](packages/enter-fmap/README.md) ([Engine guide](docs/engines/enter-fmap.md))
- [ENTER-PRS (Experimental ADR-005)](packages/enter-prs/README.md) ([Engine guide](docs/engines/enter-prs.md))
- [ENTER-Cell (ENTER-SIS 4.0)](packages/enter-cell/README.md) ([Engine guide](docs/engines/enter-cell.md))
- [ENTER-Spatial (ENTER-SIS 4.0)](packages/enter-spatial/README.md) ([Engine guide](docs/engines/enter-spatial.md))

## Technical reference & governance

- [CLI reference (24 commands)](docs/reference/cli.md)
- [Python API](docs/reference/python-api.md)
- [Scientific invariants (INV-001 to INV-012)](docs/governance/scientific-invariants.md)
- [Interpretation boundaries (DISC-001 to DISC-008)](docs/governance/interpretation-boundaries.md)
- [Seven ledgers](docs/governance/seven-ledgers.md)
- [Claims policy](docs/governance/claims-policy.md)
- [Cross-repository validation provenance](docs/reproducibility/validation-provenance.md)

## Machine-readable evidence & LLM guides

- [Validation catalog](docs/catalog/validation.json)
- [Validation snapshot](docs/catalog/validation-snapshot.json)
- [Capability evidence catalog](docs/catalog/capability-evidence.json)
- [Validation studies catalog](docs/catalog/validation-studies.json)
- [Packages catalog](docs/catalog/packages.json)
- [CLI catalog](docs/catalog/cli.json)
- [Context packs (A-L)](docs/llm/context-packs.md)
- [Retrieval index](docs/catalog/retrieval-index.jsonl)

## Important interpretation rules

- Documented functionality is not necessarily implemented; implemented functionality is not necessarily empirically validated.
- `TARGET_REVISION_UNVERIFIED` means current `0.4.0` release commits have no imported ENTER-VALIDATE passes yet.
- Validation dimensions `V1`-`V5` are never collapsed into a single score.
- Synthetic demonstrations do not establish empirical evidence.
- Estimator agreement is not independent replication (`N_analysis_methods != N_independent_datasets`).
- Missing evidence (`MISS != 0.0`) and blocked states (`BLOCKED_DATA`, `BLOCKED_CAPABILITY`) are never coerced to `0.0` or `PASSED`.
- Computational results do not establish causal identification (`V3`) or clinical validity (`E5`). `BAR_INCREMENT = 0`.
"""


def main() -> int:
    (REPO_ROOT / "llms.txt").write_text(CONTENT.strip() + "\n", encoding="utf-8")
    print("Generated llms.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
