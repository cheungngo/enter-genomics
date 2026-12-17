"""Integration tests verifying enter-fmap inside enter-genomics (ENTER-SIS 3.0 target)."""

from __future__ import annotations

import json
from pathlib import Path

from enter_fmap import EvidenceBundle, MissingnessState, MissingWitness
from enter_fmap.adapters import bundle_to_domain_envelope, probe_enter_core, probe_enter_genomics, to_enter_genomics_missing_witness
from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.results import ImplementationAvailability
from enter_genomics.registry import find_repo_root


def test_enter_fmap_discovered_by_enter_genomics() -> None:
    caps = discover_capabilities()
    assert "enter-fmap" in caps
    assert caps["enter-fmap"].availability == ImplementationAvailability.AVAILABLE
    assert caps["enter-fmap"].installed_version == "0.1.0"
    assert probe_enter_core()["available"] is True
    assert probe_enter_genomics()["available"] is True


def test_enter_fmap_to_enter_genomics_adapters() -> None:
    root = find_repo_root()
    raw = json.loads((root / "packages/enter-fmap/examples/ambiguity/bundle.json").read_text(encoding="utf-8"))
    bundle = EvidenceBundle.from_dict(raw)
    env = bundle_to_domain_envelope(bundle)
    assert env.engine == "enter-fmap"
    assert env.entity_id == bundle.result_id
    assert env.experimental is True
    assert env.payload["bar_increment"] == 0
    assert env.payload["promotable"] is False

    mw = MissingWitness("modality_b", MissingnessState.NOT_MEASURED, reason="not collected")
    eg_mw = to_enter_genomics_missing_witness(mw)
    assert eg_mw.source_engine == "enter-fmap"
