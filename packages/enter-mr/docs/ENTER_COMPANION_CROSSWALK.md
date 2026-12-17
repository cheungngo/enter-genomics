# ENTER Calculus Companion Documentary Crosswalk

> **Documentary-Source Separation Lock (MR-462):** Entries below document software-engineering and epistemic-reporting design patterns inspired by `enter.grok.me`. They are **not** imported as substantive statistical theorems or causal-identification proofs.

| Documentary Pattern | ENTER-MR Adaptation | Enforcement Module | Issue | Status |
|---|---|---|---|---|
| `Imported-Datum-Measure-A` (`ENTER-IMPORTED-DATUM-001`) | Measurement contracts for imported GWAS, LD, QTL, and family datasets requiring content-hash identity certificates | `ingest/schema.py` | MR-402 | Implemented |
| Grounded / Develop / Plain modes | Three epistemic interpretations of one MR study in offline Scientific Companion v2 | `reporting/companion.py` | MR-450 | Implemented |
| Problems progress bars | `IdentificationClosureLedger` (progress bars for operational checks only; unresolved causal assumptions separate) | `contracts/obligations.py` | MR-451 | Implemented |
| Recorded work that does not count | `EvidenceContribution.RECORDED_NONCOUNTING` separating estimator multiplicity from independent replication | `contracts/obligations.py`, `audit/evidence_ledger.py` | MR-452 | Implemented |
| Conjectures registry | `CausalObligation` register (`OBL-01`–`OBL-07`) with `testability`, `nonclosing_evidence`, and `claim_restriction` | `contracts/obligations.py` | MR-453 | Implemented |
| `Oai290-A` typed boundaries | Identified, weakly identified, non-identified, and missing outcomes (`MISS != 0.0`) | `contracts/missingness.py`, `contracts/identification.py` | MR-454 | Implemented |
| `Oai280-C` operational certification | Mandatory `ExecutionWitness` for every requested estimator | `study.py`, `contracts/results.py` | MR-455 | Implemented |
| `Oai280-A` label separation | Distinct `ImplementationKind` and `MethodValidationRecord` (`V0`–`V6`) | `registry/methods.py` | MR-456 | Implemented |
| `Oai282-A` finite certificates | Scoped `CausalIdentificationCertificate`, LD orientation certificates, and calibration artifacts | `identification/geometry.py`, `calibration/synthetic.py` | MR-457 | Implemented |
| `Oai279-A` finite verification | Reproducible Gate E reference comparison artifacts | `reference/comparison.py`, `audit/gates.py` | MR-458 | Implemented |
| `I-C-Th-v1` separate ledgers | Five-ledger separation (`FiveLedgerRecord`) separating computational and causal evidence | `contracts/results.py` | MR-459 | Implemented |
| `II-DST` open ledger | Persistent unresolved obligations that reopen on input/model change | `contracts/obligations.py`, `workflow/compare.py` | MR-460 | Implemented |
| KernelCheck-style hygiene | Invalid-to-valid AST guards and negative-control scientific refusal suite | `audit/linter.py`, `cli.py` | MR-461 | Implemented |
