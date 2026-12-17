# ENTER-FMAP Scientific Governance

## Standing Invariants

All 25 standing invariants (`FMAP-INV-001` through `FMAP-INV-025`) are registered in `registries/invariants.toml`. In particular:

- `BAR_INCREMENT = 0` (`FMAP-INV-001`)
- `MISS != 0.0` (`FMAP-INV-002`)
- Experimental methods are non-promotable by default (`FMAP-INV-018`)
- All scientific guards remain active under `python -O` (`FMAP-INV-020`)

## Five Independently Evaluated Dimensions

Every `EvidenceBundle` separates:
1. Numerical validity (`numerical_assessment`)
2. Model adequacy (`identification.model_assumptions` & `limitations`)
3. Identifiability (`identification.status`)
4. Calibration (`calibration.status` & `coverage_guarantee`)
5. Interpretability (`certification.decision` & `governance`)

These axes are never collapsed into a single scalar confidence score.

## Seven Local Evidence Record Families (L1–L7)

- **L1 — Identity:** Method identity and scientific target (`MethodIdentity`)
- **L2 — Inputs:** Input representation and typed missingness (`MissingWitness`)
- **L3 — Execution:** Execution status and numerical witnesses (`ExecutionWitness`, `NumericalAssessment`)
- **L4 — Identification:** Observational equivalence and unresolved ambiguity (`IdentificationAssessment`)
- **L5 — Calibration:** Statistical guarantee and evaluation evidence (`CalibrationAssessment`)
- **L6 — Claims:** Claim-specific certificates and restrictions (`ClaimCertificate`, `GovernanceDecision`)
- **L7 — Provenance:** Artifact hashes, ancestry, and independent-evidence counts (`ProvenanceRecord`)
