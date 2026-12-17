"""Generate compact root llms.txt from verified documentation paths."""

from __future__ import annotations

from _common import REPO_ROOT

CONTENT = """# ENTER-Genomics

> A unified Python computational genomics research platform organized around seven scientific engines, ENTER-SIS 3.0, reproducibility, and seven-ledger scientific evidence governance.

## Essential documentation

- [README](README.md): Authoritative project overview, quick facts, and navigation.
- [Agent instructions](AGENTS.md): Repository working rules and scientific constraints for AI agents.
- [Project context](docs/llm/project-context.md): Compact architectural and epistemic context.
- [Implementation status](docs/implementation-status.md): Current capability maturity and verification matrix.
- [Known limitations](docs/known-limitations.md): Explicit scope limits and open work.

## Architecture

- [Architecture overview](docs/architecture/overview.md)
- [Repository map](docs/architecture/repository-map.md)
- [ENTER-SIS 3.0](docs/architecture/enter-sis-3.md)
- [Execution lifecycle](docs/architecture/execution-lifecycle.md)
- [Compatibility](docs/architecture/compatibility.md)

## Scientific packages

- [ENTER-Core](packages/enter-core/README.md)
- [ENTER-LDSC](packages/enter-ldsc/README.md)
- [ENTER-MAGMA](packages/enter-magma/README.md)
- [ENTER-TWAS](packages/enter-twas/README.md)
- [ENTER-COLOC](packages/enter-coloc/README.md)
- [ENTER-MR](packages/enter-mr/README.md)
- [CGR-Enter](packages/cgr-enter/README.md)

## Technical reference

- [CLI reference](docs/reference/cli.md)
- [Python API](docs/reference/python-api.md)
- [Configuration and manifests](docs/reference/manifests.md)
- [Result types](docs/reference/result-types.md)
- [Error codes](docs/reference/error-codes.md)

## Scientific governance

- [Scientific invariants](docs/governance/scientific-invariants.md)
- [Evidence model](docs/governance/evidence-model.md)
- [Seven ledgers](docs/governance/seven-ledgers.md)
- [Claims policy](docs/governance/claims-policy.md)
- [Missingness semantics](docs/governance/missingness.md)
- [Interpretation boundaries](docs/governance/interpretation-boundaries.md)

## Reproducibility

- [Provenance](docs/reproducibility/provenance.md)
- [Verification](docs/reproducibility/verification.md)
- [Execution witnesses](docs/reproducibility/execution-witnesses.md)

## LLM guides & machine-readable catalogs

- [Task routing](docs/llm/task-routing.md)
- [Source-of-truth authority matrix](docs/llm/source-of-truth.md)
- [Anti-hallucination common mistakes](docs/llm/common-mistakes.md)
- [Context packs](docs/llm/context-packs.md)
- [Repository catalog](docs/catalog/repository.json)
- [Packages catalog](docs/catalog/packages.json)
- [Public API catalog](docs/catalog/public-api.json)
- [CLI catalog](docs/catalog/cli.json)
- [Capabilities catalog](docs/catalog/capabilities.json)
- [Invariants catalog](docs/catalog/invariants.json)
- [Glossary catalog](docs/catalog/glossary.json)

## Important interpretation rules

- Documented functionality is not necessarily implemented; implemented functionality is not necessarily scientifically validated.
- Synthetic demonstrations do not establish empirical evidence.
- Estimator agreement is not independent replication (`N_analysis_methods != N_independent_datasets`).
- Missing evidence (`MISS != 0.0`) is not evidence of absence.
- Computational results do not automatically establish causal identification or clinical evidence.
"""


def main() -> int:
    (REPO_ROOT / "llms.txt").write_text(CONTENT.strip() + "\n", encoding="utf-8")
    print("Generated llms.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
