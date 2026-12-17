# ADR-001: Independent Package with ENTER-Genomics Integration

## Status
Accepted (v0.1.0)

## Decision
Keep enter-fmap as a self-contained installable package under packages/enter-fmap with its own namespace and history, targeting ENTER-SIS 3.0.

## Related Invariants
See `registries/invariants.toml` (`BAR_INCREMENT = 0`, `FMAP-INV-020`).
