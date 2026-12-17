"""Explicitly quarantined research program descriptors (FMAP-R1 through FMAP-R4).

Do NOT re-export these descriptors under the stable enter_fmap root namespace.
All programs here are EXPERIMENTAL, THEORY_INCOMPLETE, NOT_EMPIRICALLY_VALIDATED,
and NON_PROMOTABLE by default (FMAP-INV-018).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ResearchProgramDescriptor:
    id: str
    name: str
    principal_question: str
    status: tuple[str, ...] = (
        "EXPERIMENTAL",
        "THEORY_INCOMPLETE",
        "NOT_EMPIRICALLY_VALIDATED",
        "NON_PROMOTABLE",
    )
    bar_increment: int = 0


FIBRE_SUSIE = ResearchProgramDescriptor(
    id="FMAP-R1",
    name="Fibre-SuSiE",
    principal_question="When are apparently distinct explanations observationally distinguishable?",
)

QUARANTINE_SUSIE = ResearchProgramDescriptor(
    id="FMAP-R2",
    name="Quarantine-SuSiE",
    principal_question="How should numerical corruption, background heterogeneity, and cancellation affect interpretation?",
)

HERALDED_CTWAS = ResearchProgramDescriptor(
    id="FMAP-R3",
    name="Heralded-cTWAS",
    principal_question="How should missing evidence, equivalent explanations, and sequential evidence affect interpretation?",
)

ENTER_CERT = ResearchProgramDescriptor(
    id="FMAP-R4",
    name="ENTER-Cert",
    principal_question="Which statistical and computational claims can be supported under explicitly declared assumptions?",
)

ALL_RESEARCH_PROGRAMS = (FIBRE_SUSIE, QUARANTINE_SUSIE, HERALDED_CTWAS, ENTER_CERT)

__all__ = [
    "ALL_RESEARCH_PROGRAMS",
    "ENTER_CERT",
    "FIBRE_SUSIE",
    "HERALDED_CTWAS",
    "QUARANTINE_SUSIE",
    "ResearchProgramDescriptor",
]
