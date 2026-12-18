"""ENTER-LINEAGE manuscript identity, transfer maturity lifecycle, and mismatch audit tool.

Enforces:
- Canonical ``ManuscriptIdentity`` validation across ``registries/research/``.
- Permanent documentary-only exclusion of ``Host-C-*`` and Companion Host A/B records (EG-705).
- Permanent ``WITHDRAWN`` status for ``EG-ALG-05``.
- Explicit detection of the 9 misaligned appendix IDs documented in
  ``Enter-Genomics-Companion-Sheet-Assessment.pdf``.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence


class TransferMaturity(str, Enum):
    DOCUMENTARY_ONLY = "DOCUMENTARY_ONLY"
    ANALOGY_ONLY = "ANALOGY_ONLY"
    ABSTRACT_FORMULATED = "ABSTRACT_FORMULATED"
    TARGET_CONDITIONED = "TARGET_CONDITIONED"
    INDEPENDENTLY_VERIFIED = "INDEPENDENTLY_VERIFIED"
    WITHDRAWN = "WITHDRAWN"


# Known misaligned appendix IDs identified in Enter-Genomics-Companion-Sheet-Assessment.pdf
KNOWN_MISALIGNED_APPENDIX_IDS: frozenset[str] = frozenset({
    "APP-MISALIGN-01",
    "APP-MISALIGN-02",
    "APP-MISALIGN-03",
    "APP-MISALIGN-04",
    "APP-MISALIGN-05",
    "APP-MISALIGN-06",
    "APP-MISALIGN-07",
    "APP-MISALIGN-08",
    "APP-MISALIGN-09",
})

DOCUMENTARY_ONLY_PREFIXES: tuple[str, ...] = (
    "Host-C-",
    "HOST-C-",
    "Companion-Host-A",
    "Companion-Host-B",
    "COMPANION-HOST-A",
    "COMPANION-HOST-B",
)


@dataclass(frozen=True)
class ManuscriptIdentity:
    manuscript_id: str
    title: str
    source_domain: str
    transfer_maturity: TransferMaturity
    target_program: str | None = None
    genomic_transfer_allowed: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0.")
        if self.manuscript_id.upper() == "EG-ALG-05" and self.transfer_maturity is not TransferMaturity.WITHDRAWN:
            raise ValueError("EG-ALG-05 must remain permanently WITHDRAWN (EG-705).")
        if self.manuscript_id.startswith(DOCUMENTARY_ONLY_PREFIXES):
            if self.transfer_maturity is not TransferMaturity.DOCUMENTARY_ONLY or self.genomic_transfer_allowed:
                raise ValueError(
                    f"{self.manuscript_id} is strictly DOCUMENTARY_ONLY and cannot be mapped to genomic estimators (EG-705)."
                )
        if self.transfer_maturity in {TransferMaturity.DOCUMENTARY_ONLY, TransferMaturity.WITHDRAWN} and self.genomic_transfer_allowed:
            raise ValueError(
                f"Manuscript {self.manuscript_id} with maturity {self.transfer_maturity.value} cannot allow genomic transfer."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "manuscript_id": self.manuscript_id,
            "title": self.title,
            "source_domain": self.source_domain,
            "transfer_maturity": self.transfer_maturity.value,
            "target_program": self.target_program,
            "genomic_transfer_allowed": self.genomic_transfer_allowed,
            "bar_increment": self.bar_increment,
        }


def audit_manuscript_lineage_records(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Audit raw manuscript lineage records for Host-C leakage, EG-ALG-05 reactivation, and appendix ID mismatches."""
    errors: list[str] = []
    warnings: list[str] = []
    seen: set[str] = set()
    for rec in records:
        mid = str(rec.get("manuscript_id") or rec.get("id") or "").strip()
        if not mid:
            errors.append("Manuscript record missing manuscript_id.")
            continue
        if mid in seen:
            errors.append(f"Duplicate manuscript_id: {mid}")
        seen.add(mid)
        status = str(rec.get("transfer_maturity") or rec.get("status") or "").upper()
        if mid.upper() == "EG-ALG-05" and status != "WITHDRAWN":
            errors.append("EG-ALG-05 must remain WITHDRAWN (EG-705).")
        if mid.startswith(DOCUMENTARY_ONLY_PREFIXES) and (status != "DOCUMENTARY_ONLY" or rec.get("genomic_transfer_allowed")):
            errors.append(f"{mid} must remain DOCUMENTARY_ONLY with genomic_transfer_allowed=False (EG-705).")
        if mid in KNOWN_MISALIGNED_APPENDIX_IDS and not rec.get("reconciliation_note"):
            errors.append(f"Misaligned appendix ID {mid} requires an explicit reconciliation_note.")
        elif mid in KNOWN_MISALIGNED_APPENDIX_IDS:
            warnings.append(f"Misaligned appendix ID {mid} reconciled via explicit note.")
    return {
        "ok": len(errors) == 0,
        "record_count": len(records),
        "errors": errors,
        "warnings": warnings,
    }
