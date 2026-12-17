"""Statistical calibration and synthetic structural benchmarks."""

from enter_mr.calibration.synthetic import (
    SCENARIO_CATALOG,
    SyntheticDataset,
    generate_synthetic_scenario,
    run_null_calibration,
)

__all__ = [
    "SCENARIO_CATALOG",
    "SyntheticDataset",
    "generate_synthetic_scenario",
    "run_null_calibration",
]
