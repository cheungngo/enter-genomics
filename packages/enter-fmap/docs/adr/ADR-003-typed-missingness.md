# ADR-003: Mandatory Typed Missingness (MISS != 0.0)

## Status
Accepted (v0.1.0)

## Decision
Represent missingness using a ten-state taxonomy separating OBSERVED_ZERO from all non-observed states.

## Related Invariants
See `registries/invariants.toml` (`BAR_INCREMENT = 0`, `FMAP-INV-020`).
