---
document_id: GOV-GATES-001
title: Platform Release Gates A-P
document_type: governance
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - gates
  - release
  - verification
---
# Platform Release Gates A–P

Defined in `src/enter_genomics/governance/gates.py` (`evaluate_platform_gates`, CLI: `enter-genomics verify-gates`):
A (Repository migration), B (Packaging), C (Backward compatibility), D (Numerical correctness), E (Typed missingness), F (Variant and LD integrity), G (Method identity), H (Interoperability), I (Reference parity), J (Statistical calibration), K (Causal identification), L (Evidence independence), M (Claims governance), N (Reproducibility), O (Scientific Companion), P (Release readiness). Gates lacking executed evidence honestly report `NOT_RUN` or `INCONCLUSIVE`.
