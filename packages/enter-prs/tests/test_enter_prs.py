"""Smoke and invariant tests for enter-prs (ENG-PRS, ENTER-SHIELD)."""

from __future__ import annotations

import numpy as np

import enter_prs


def test_enter_prs_metadata_and_invariants() -> None:
    assert enter_prs.BAR_INCREMENT == 0
    assert enter_prs.EXPERIMENTAL is True
    assert enter_prs.PROMOTABLE is False
    assert enter_prs.COMPONENT_ID == "ENG-PRS"
    assert isinstance(enter_prs.__version__, str) and enter_prs.__version__


def test_enter_prs_capabilities_tv_bound_and_stacking() -> None:
    caps = enter_prs.get_capabilities()
    assert caps["component_id"] == "ENG-PRS"
    assert caps["bar_increment"] == 0
    assert caps["promotable"] is False

    bound = enter_prs.bounded_loss_tv_bound(
        loss_upper_bound=1.0,
        joint_tv_distance=0.10,
    )
    assert bound >= 0.10

    geom = enter_prs.assess_stacking_geometry(
        np.eye(2),
        ("prs_eur", "prs_eas"),
    )
    assert geom is not None
