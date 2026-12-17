"""Verification checks for ClaimCertificate and EvidenceBundle (FMAP-INV-015..019)."""

from __future__ import annotations

from collections.abc import Collection

from enter_fmap.contracts.certification import ClaimCertificate, Decision, ExecutionStatus
from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.contracts.verification import GateOutcome, VerificationReport
from enter_fmap.provenance.records import count_independent_evidence


def verify_claim_certificate(
    cert: ClaimCertificate,
    *,
    available_evidence_ids: Collection[str] | None = None,
) -> VerificationReport:
    """Verify a single ClaimCertificate against scope, witness, and evidence-reference obligations."""
    checks: list[GateOutcome] = []
    errors: list[str] = []

    has_scope = bool(cert.scope.strip())
    checks.append(GateOutcome("CERT-SCOPE", has_scope or cert.decision is not Decision.CERTIFIED, "Scope declared."))

    if cert.decision is Decision.CERTIFIED:
        if available_evidence_ids is not None:
            missing = [ref for ref in cert.evidence_refs if ref not in available_evidence_ids]
            ok = len(missing) == 0
            checks.append(
                GateOutcome(
                    "CERT-EVIDENCE-RESOLVES",
                    ok,
                    "All evidence_refs resolved." if ok else f"Unresolved evidence_refs: {missing}",
                )
            )
            if not ok:
                errors.append(f"Unresolved evidence_refs: {missing}")

        dedup = count_independent_evidence(cert.evidence_refs)
        checks.append(
            GateOutcome(
                "CERT-DEDUP-EVIDENCE",
                dedup["independent_source_count"] >= 1,
                f"{dedup['independent_source_count']} unique evidence refs ({dedup['duplicate_count']} duplicates ignored).",
            )
        )

    return VerificationReport(
        target_id=cert.claim_id,
        passed=len(errors) == 0 and all(c.passed for c in checks),
        checks=tuple(checks),
        errors=tuple(errors),
        bar_increment=0,
    )


def verify_bundle(bundle: EvidenceBundle) -> VerificationReport:
    """Verify an EvidenceBundle across governance, provenance, missingness, and certification gates."""
    checks: list[GateOutcome] = []
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Governance BAR_INCREMENT == 0 & experimental quarantine
    gov_ok = (bundle.governance.bar_increment == 0) and not (
        bundle.governance.experimental and bundle.governance.promotable
    )
    checks.append(GateOutcome("BUNDLE-GOVERNANCE", gov_ok, "BAR_INCREMENT=0 and experimental quarantine intact."))
    if not gov_ok:
        errors.append("Governance invariant violation detected.")

    # 2. Provenance presence for executed bundles
    prov_ok = True
    if bundle.execution_status is ExecutionStatus.COMPLETED:
        prov_ok = bool(bundle.provenance.execution_witnesses or bundle.provenance.artifact_hashes)
    checks.append(
        GateOutcome(
            "BUNDLE-PROVENANCE",
            prov_ok,
            "Provenance witnesses present." if prov_ok else "Completed execution lacks provenance witnesses.",
        )
    )
    if not prov_ok:
        errors.append("Completed bundle is missing provenance witnesses or artifact hashes (FMAP-INV-017).")

    # 3. Missingness honesty check
    miss_ok = all(
        (m.observed_value is None) if m.is_missing else (m.observed_value is not None)
        for m in bundle.missing_witnesses
    )
    checks.append(GateOutcome("BUNDLE-MISSINGNESS", miss_ok, "All MissingWitness records preserve MISS != 0.0."))

    # 4. Claim certificates check
    avail = set(bundle.provenance.evidence_sources) | {w.witness_id for w in bundle.provenance.execution_witnesses}
    for cert in bundle.certified_claims:
        rep = verify_claim_certificate(cert, available_evidence_ids=avail if avail else None)
        checks.extend(rep.checks)
        errors.extend(rep.errors)

    if bundle.evidence_origin.value in ("abstract_fixture", "synthetic"):
        warnings.append(f"Evidence origin is {bundle.evidence_origin.value}; not empirical validation.")

    return VerificationReport(
        target_id=bundle.result_id,
        passed=len(errors) == 0 and all(c.passed for c in checks),
        checks=tuple(checks),
        errors=tuple(errors),
        warnings=tuple(warnings),
        bar_increment=0,
    )
