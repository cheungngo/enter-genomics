"""Abstract tests for quarantined Cascade-OPERA (RESOLVE-R2) contracts."""

from __future__ import annotations

import pytest

from enter_coloc.experimental.cascade_opera import (
    CascadeCompatibilityStatus,
    ConfigurationStatus,
    LayerAvailabilityState,
    LayerRecord,
    MultiLayerEvidence,
)


def test_cascade_opera_missingness_and_nonunique_closure() -> None:
    ev = MultiLayerEvidence(
        evidence_id="COP-1",
        layers=(
            LayerRecord("eQTL", LayerAvailabilityState.OBSERVED, observed_signal=True),
            LayerRecord("pQTL", LayerAvailabilityState.NOT_MEASURED),
        ),
        configuration_status=ConfigurationStatus.PARTIAL_CONFIGURATION,
        compatibility_status=CascadeCompatibilityStatus.MULTIPLE_STRUCTURES_COMPATIBLE,
        compatible_explanations=("SERIAL:A->B->C", "CONCURRENT:A->B,A->C"),
    )
    assert ev.to_dict()["causal_certificate_issued"] is False

    with pytest.raises(ValueError):
        LayerRecord("pQTL", LayerAvailabilityState.NOT_MEASURED, exclusion_claimed=True)

    with pytest.raises(ValueError):
        MultiLayerEvidence(
            evidence_id="COP-BAD",
            layers=(LayerRecord("eQTL", LayerAvailabilityState.OBSERVED, observed_signal=True),),
            configuration_status=ConfigurationStatus.NON_UNIQUE_CLOSURE,
            compatibility_status=CascadeCompatibilityStatus.MULTIPLE_STRUCTURES_COMPATIBLE,
            compatible_explanations=("SERIAL", "CONCURRENT"),
            ordering_identified=True,
        )
