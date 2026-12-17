"""Platform-wide ADR-005 experimental research quarantine (EG-035)."""

from __future__ import annotations

from typing import Any

from enter_genomics.contracts.results import (
    IdentificationState,
    ImplementationKind,
    ObservationState,
    ScientificResultV3,
    ValidationState,
)


class ExperimentalQuarantineError(PermissionError):
    """Raised when experimental modules are invoked without explicit opt-in."""


def run_experimental_probe(
    name: str,
    payload: Any,
    *,
    allow_experimental: bool = False,
    study_id: str = "experimental",
) -> ScientificResultV3:
    if not allow_experimental:
        raise ExperimentalQuarantineError(
            f"ADR-005 quarantine: experimental probe {name!r} requires explicit allow_experimental=True."
        )
    return ScientificResultV3(
        result_id=f"exp:{name}",
        study_id=study_id,
        hypothesis_id="exploratory",
        engine="enter-genomics.experimental",
        method_id=f"experimental.{name}",
        method_version="0.1.0-exp",
        estimand="exploratory_diagnostic",
        value=payload,
        uncertainty=None,
        observation_state=ObservationState.OBSERVED,
        identification_state=IdentificationState.NOT_APPLICABLE,
        validation_state=ValidationState.NOT_VALIDATED,
        implementation_kind=ImplementationKind.EXPERIMENTAL_RESEARCH,
        experimental=True,
        bar_increment=0,
    )
