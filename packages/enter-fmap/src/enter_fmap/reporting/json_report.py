"""Deterministic JSON report serialization."""

from __future__ import annotations

import json

from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.contracts.verification import VerificationReport


def render_json_report(bundle: EvidenceBundle, verification: VerificationReport) -> str:
    payload = {
        "bundle": bundle.to_dict(),
        "verification": verification.to_dict(),
        "offline": True,
        "mode": "grounded",
    }
    return json.dumps(payload, indent=2, sort_keys=True)
