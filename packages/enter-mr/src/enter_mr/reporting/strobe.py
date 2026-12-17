"""Section 27.5 & MR-464: Structured 20-item STROBE-MR reporting evidence crosswalk.

Preserves the STROBE-MR distinction between transparent reporting and causal validity:
never computes a misleading overall percentage of causal validity and flags author-required items.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ReportingStatus(str, Enum):
    AUTOMATICALLY_POPULATED = "AUTOMATICALLY_POPULATED"
    PARTIALLY_POPULATED = "PARTIALLY_POPULATED"
    AUTHOR_INPUT_REQUIRED = "AUTHOR_INPUT_REQUIRED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    MISSING = "MISSING"
    REVIEWED = "REVIEWED"


STROBE_MR_ITEMS: tuple[tuple[int, str, str], ...] = (
    (1, "Title and abstract", "Study Overview"),
    (2, "Background", "Registered Causal Question"),
    (3, "Objectives", "Estimand and Population"),
    (4, "Study design and data sources", "Genetic Data Provenance"),
    (5, "Assumptions", "Identification Geometry"),
    (6, "Statistical methods: main analysis", "Classical MR Results"),
    (7, "Assessment of assumptions", "Identification Geometry"),
    (8, "Sensitivity analyses and additional analyses", "Pleiotropy Sensitivity Frontier"),
    (9, "Software and pre-registration", "Open Obligations and Reproducibility"),
    (10, "Descriptive data", "Allele Harmonization and LD"),
    (11, "Main results", "Classical MR Results"),
    (12, "Assessment of assumptions (results)", "Sample Overlap and Covariance"),
    (13, "Sensitivity analyses (results)", "Competing Causal Explanations"),
    (14, "Key results", "Plain Explanation"),
    (15, "Limitations", "Open Obligations and Reproducibility"),
    (16, "Interpretation", "Plain Explanation"),
    (17, "Generalizability", "Estimand and Population"),
    (18, "Funding", "Open Obligations and Reproducibility"),
    (19, "Data and data sharing", "Genetic Data Provenance"),
    (20, "Conflicts of interest", "Open Obligations and Reproducibility"),
)


@dataclass(frozen=True)
class StrobeMRItem:
    item_number: int
    title: str
    status: str
    evidence_source: str
    report_section: str
    missing_information: str
    explanation: str
    human_review_required: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "item_number": self.item_number,
            "item_id": f"STROBE-MR-{self.item_number:02d}",
            "title": self.title,
            "status": self.status,
            "evidence_source": self.evidence_source,
            "report_section": self.report_section,
            "missing_information": self.missing_information,
            "human_review_required": self.human_review_required,
            "explanation": self.explanation,
        }


def build_strobe_mr_checklist(
    *,
    has_estimand: bool,
    has_harmonization: bool,
    has_identification: bool,
    has_estimators: bool,
    has_sensitivity: bool,
    has_overlap_verified: bool = False,
) -> dict[str, Any]:
    """Generate the 20-item STROBE-MR evidence crosswalk without computing a validity score (MR-464)."""
    items: list[dict[str, Any]] = []
    for num, title, section in STROBE_MR_ITEMS:
        human_rev = False
        if num in (1, 2, 14, 15, 16, 17):
            status = ReportingStatus.PARTIALLY_POPULATED.value
            missing = "Requires author contextual narrative and clinical/biological framing."
            source = "manifest.frozen.json / report.html"
            human_rev = True
        elif num in (4, 9, 19):
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value
            missing = ""
            source = "manifest.frozen.json / input_certificates.json / execution_plan.json"
        elif num == 3:
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value if has_estimand else ReportingStatus.MISSING.value
            missing = "" if has_estimand else "EstimandContract missing"
            source = "estimands.json"
        elif num in (5, 7):
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value if has_identification else ReportingStatus.MISSING.value
            missing = "" if has_identification else "Identification audit missing"
            source = "identification.json / assumptions.json"
        elif num == 12:
            if not has_identification:
                status = ReportingStatus.MISSING.value
                missing = "Identification audit missing"
            elif has_overlap_verified:
                status = ReportingStatus.AUTOMATICALLY_POPULATED.value
                missing = ""
            else:
                status = ReportingStatus.PARTIALLY_POPULATED.value
                missing = "Sample overlap provenance is unverified."
                human_rev = True
            source = "sample_overlap.json / covariance.json / assumptions.json"
        elif num == 10:
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value if has_harmonization else ReportingStatus.MISSING.value
            missing = "" if has_harmonization else "Harmonization certificate missing"
            source = "harmonization.json / instrument_summary.json"
        elif num in (6, 11):
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value if has_estimators else ReportingStatus.MISSING.value
            missing = "" if has_estimators else "Estimator results missing"
            source = "estimator_results.json / confidence_sets.json / execution_witnesses.json"
        elif num in (8, 13):
            status = ReportingStatus.AUTOMATICALLY_POPULATED.value if has_sensitivity else ReportingStatus.MISSING.value
            missing = "" if has_sensitivity else "Sensitivity analyses missing"
            source = "sensitivity.json / unresolved_obligations.json"
        else:
            status = ReportingStatus.AUTHOR_INPUT_REQUIRED.value
            missing = "Funding and COI disclosures must be supplied by study authors."
            source = "author_metadata"
            human_rev = True

        items.append(
            StrobeMRItem(
                item_number=num,
                title=title,
                status=status,
                evidence_source=source,
                report_section=section,
                missing_information=missing,
                human_review_required=human_rev,
                explanation="Transparent reporting crosswalk item; does not constitute a causal validity score.",
            ).to_dict()
        )

    return {
        "schema": "STROBE-MR-20-v2",
        "validity_score_computed": False,
        "automatic_compliance_claimed": False,
        "note": "STROBE-MR tracks reporting transparency, not causal validity; author review is required for contextual items.",
        "items": items,
    }
