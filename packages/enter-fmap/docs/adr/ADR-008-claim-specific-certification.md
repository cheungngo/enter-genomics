# ADR-008: Claim-Specific Three-Way Certification

## Status
Accepted (v0.1.0)

## Decision
Prohibit unqualified CERTIFIED outputs; require explicit scope, evidence_refs, and verification_witnesses; separate execution failure from exclusion.

## Related Invariants
See `registries/invariants.toml` (`BAR_INCREMENT = 0`, `FMAP-INV-020`).
