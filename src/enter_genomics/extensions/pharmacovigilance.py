"""ENTER-Pharmacovigilance (internal experimental extension): typed counts, snapshot windows, and claim guards (PLAN-030 / Section 12)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


class PharmacovigilanceStatus(str, Enum):
    VERIFIED_ZERO_REPORTS = "VERIFIED_ZERO_REPORTS"
    SUCCESS = "SUCCESS"
    NO_MATCHING_RECORDS = "NO_MATCHING_RECORDS"
    RATE_LIMITED = "RATE_LIMITED"
    QUERY_INVALID = "QUERY_INVALID"
    NETWORK_FAILURE = "NETWORK_FAILURE"
    SERVER_FAILURE = "SERVER_FAILURE"
    INCOMPLETE_RESPONSE = "INCOMPLETE_RESPONSE"


@dataclass(frozen=True)
class PharmacovigilanceCount:
    """Typed spontaneous-report count: failed API calls NEVER return 0 (103E-G-002)."""

    value: int | None
    query_digest: str
    retrieval_timestamp: str
    source_snapshot: str
    status: PharmacovigilanceStatus
    missing_reason: MissingReason | None = None

    def __post_init__(self) -> None:
        failed_states = {
            PharmacovigilanceStatus.RATE_LIMITED,
            PharmacovigilanceStatus.QUERY_INVALID,
            PharmacovigilanceStatus.NETWORK_FAILURE,
            PharmacovigilanceStatus.SERVER_FAILURE,
            PharmacovigilanceStatus.INCOMPLETE_RESPONSE,
        }
        if self.status in failed_states and self.value is not None:
            raise ScientificInvariantError(
                "PV-001",
                f"Failed OpenFDA/FAERS query ({self.status.value}) must carry value=None, never 0 (MISS != 0.0).",
            )
        if self.status is PharmacovigilanceStatus.VERIFIED_ZERO_REPORTS and self.value != 0:
            raise ScientificInvariantError("PV-002", "VERIFIED_ZERO_REPORTS requires value == 0.")

    def to_lifted(self) -> Lifted[int]:
        if self.value is None:
            return Lifted.missing(
                self.missing_reason or MissingReason.DOWNLOAD_FAILED,
                source_engine="enter-genomics.extensions.pharmacovigilance",
                operation_id="PharmacovigilanceCount",
                stage="api_retrieval",
                detail=f"FAERS query failed with status={self.status.value}.",
            )
        return Lifted.observed(self.value)


def compute_ror_safe(a: PharmacovigilanceCount, b: PharmacovigilanceCount, c: PharmacovigilanceCount, d: PharmacovigilanceCount) -> dict[str, Any]:
    """Compute Reporting Odds Ratio strictly with typed missingness on empty denominators (103E-G-001)."""
    for label, cnt in (("a", a), ("b", b), ("c", c), ("d", d)):
        if cnt.value is None:
            return {
                "ror": cnt.to_lifted(),
                "claim_ceiling": "UNAVAILABLE_DISPROPORTIONALITY",
                "clinical_risk_estimated": False,
                "detail": f"Cell {label} unavailable ({cnt.status.value}).",
            }
    if b.value == 0 or c.value == 0:
        return {
            "ror": Lifted.missing(
                MissingReason.ZERO_DENOMINATOR,
                source_engine="enter-genomics.extensions.pharmacovigilance",
                operation_id="compute_ror_safe",
                stage="contingency_table",
                detail=f"Empty FAERS denominator (b={b.value}, c={c.value}).",
            ),
            "claim_ceiling": "UNAVAILABLE_DISPROPORTIONALITY",
            "clinical_risk_estimated": False,
        }
    ror = (a.value * d.value) / (b.value * c.value)
    return {
        "ror": Lifted.observed(float(ror)),
        "claim_ceiling": "SPONTANEOUS_REPORTING_DISPROPORTIONALITY_ONLY",
        "clinical_risk_estimated": False,
        "causation_established": False,
    }


def validate_snapshot_window(*, run_date: str, window_end_date: str, open_ended_allowed: bool = False) -> dict[str, Any]:
    """Detect temporal provenance inconsistencies such as future search end-dates (Section 12.2)."""
    rd = date.fromisoformat(run_date)
    ed = date.fromisoformat(window_end_date)
    if ed > rd and not open_ended_allowed:
        return {
            "valid": False,
            "flag": "FUTURE_END_DATE_IN_COMPLETED_SNAPSHOT",
            "detail": f"window_end_date ({ed.isoformat()}) exceeds run_date ({rd.isoformat()}).",
        }
    return {"valid": True, "flag": None}


def separate_developmental_hypotheses(
    *,
    exposure_index_discovery_p: float,
    exposure_index_replication_p: float,
    opc_index_discovery_p: float,
    opc_index_replication_p: float,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Keep replicated OPC expression contrast separate from unreplicated exposure index (103E-G-004)."""
    exp_rep = exposure_index_discovery_p < alpha and exposure_index_replication_p < alpha
    opc_rep = opc_index_discovery_p < alpha and opc_index_replication_p < alpha
    return {
        "exposure_index_replicated": exp_rep,
        "opc_myelination_replicated": opc_rep,
        "both_replicated": exp_rep and opc_rep,
        "claim_labels": [
            "DEVELOPMENTAL_EXPRESSION_ASSOCIATION",
            "EXTERNAL_EXPRESSION_CONCORDANCE" if opc_rep else "EXTERNAL_CONCORDANCE_UNRESOLVED",
            "DRUG_EXPOSURE_NOT_MEASURED",
            "PHARMACODYNAMIC_MECHANISM_UNIDENTIFIED",
            "CLINICAL_RISK_NOT_ESTIMATED",
        ],
    }


def adjudicate_null_mr_pharmacovigilance(
    *,
    mr_min_q: float,
    coloc_max_pp_h4: float,
    chr_x_covered: bool,
) -> dict[str, Any]:
    """Reject inferring a transient pharmacodynamic mechanism from null MR or missing chrX (103E-G-003 / 103E-G-005)."""
    chr_x_status = "EVALUATED" if chr_x_covered else MissingReason.CHR_X_NOT_COVERED.value
    return {
        "genetic_support_detected": False,
        "chr_x_status": chr_x_status,
        "pharmacodynamic_mechanism_confirmed": False,
        "claim_ceiling": "UNIDENTIFIED_MECHANISM_REPORTING_AND_EXPRESSION_ONLY",
        "mr_min_q": float(mr_min_q),
        "coloc_max_pp_h4": float(coloc_max_pp_h4),
    }
