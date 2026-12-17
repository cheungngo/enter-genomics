# Mathematical Applicability Register

Every mathematical structure implemented in `enter-mr` declares its transfer assumptions, verified conditions, unverified conditions, and epistemological status.

| Component | Genomic Analogue | Necessary Assumptions | Verified in Software | Unverified / Empirical | Epistemological Status |
|---|---|---|---|---|---|
| Signed LD orientation (`R' = D R D`) | Allele harmonization under correlated variants | Exact variant identity and signed allele correlation matrix | Orientation symmetry (`MT-051`), `r^2` rejection (`MT-052`) | Reference-to-study LD match | Established linear algebra |
| Wald / Delta / Fieller set | Single-instrument ratio inference | Bivariate normal summary statistics and valid IV | Exact quadratic set topology (`MT-069`) | Exclusion restriction & independence | Established derivation |
| Generalized IVW (`W = Sigma_Y^-1`) | Correlated *cis*-MR | Known outcome covariance, zero pleiotropy, fixed exposure effects | Audited linear solve, rank check (`MT-055`) | Error-free LD & zero direct effects | Established derivation |
| Anderson–Rubin test `T(theta_0)` | Weak-instrument-robust inference | Valid covariance specification `V(theta_0)` and zero pleiotropy | Set topology preservation (`MT-057`) | Absence of horizontal pleiotropy | Established derivation |
| SVD identification geometry (ECIG) | Multivariable exposure separability | Linear multivariable summary model `Gamma = G theta + alpha` | Numerical rank, singular values, contrast orthogonality (`MT-061`) | Statistical sufficiency of finite-sample thresholds | Derivation + diagnostic |
| Direct-effect sensitivity frontier (EPSF) | Bounded pleiotropy `|alpha_j| <= delta_j` | Known or hypothesized direct-effect bound `delta_j` | Deterministic compatibility set (`ENT336` separated from CI) | True pleiotropic bound in nature | Derivation (sensitivity, not CI) |
| Temporal resolution spectrum (ETIS) | Functional lifecourse MR | Integral linear trajectory model `Gamma_j = integral gamma_j(t) beta(t) dt` | Basis rank & null-direction reporting (`MT-063`) | Absence of feedback and informative dropout | Derivation + diagnostic |
