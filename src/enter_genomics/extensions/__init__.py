"""Internal experimental multimodal extensions (ENTER-SIS 3.1 / ADR-005 quarantined until stabilization).

Includes:
- ``transcriptomics`` (ENTER-Transcriptomics)
- ``cellular_spatial`` (ENTER-Cellular & ENTER-Spatial)
- ``epigenomics`` (ENTER-Epigenomics)
- ``pharmacovigilance`` (ENTER-Pharmacovigilance)
"""

from __future__ import annotations

from enter_genomics.extensions import cellular_spatial, epigenomics, pharmacovigilance, transcriptomics

__all__ = [
    "cellular_spatial",
    "epigenomics",
    "pharmacovigilance",
    "transcriptomics",
]
