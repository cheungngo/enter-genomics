"""Tests for foundational contracts (MR-001–MR-005) and standing invariants."""

import unittest

from enter_mr.contracts import (
    BAR_INCREMENT,
    AssumptionEntry,
    AssumptionLedger,
    AssumptionState,
    ConfidenceSet,
    ConfidenceSetKind,
    EstimandContract,
    EstimandKind,
    ExperimentalResult,
    IdentificationStatus,
    Lifted,
    MissingReason,
)


class TestContractsAndInvariants(unittest.TestCase):
    def test_standing_invariants_bar_and_miss_ne_zero(self) -> None:
        self.assertEqual(BAR_INCREMENT, 0)
        m = Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "gamma==0")
        self.assertTrue(m.is_missing)
        self.assertFalse(m.is_observed)
        self.assertNotEqual(m, 0.0)
        self.assertNotEqual(m, 0)
        self.assertNotEqual(m, m)
        with self.assertRaises(TypeError):
            float(m)
        with self.assertRaises(TypeError):
            bool(m)

    def test_incompatible_estimands_cannot_pool(self) -> None:
        total = EstimandContract("BMI", "CAD", EstimandKind.LINEAR_TOTAL_EFFECT, "SD", "log_or", "EUR", "lifetime")
        cond = EstimandContract(
            "BMI", "CAD", EstimandKind.CONDITIONAL_DIRECT_EFFECT, "SD", "log_or", "EUR", "lifetime", ("SBP",)
        )
        within = EstimandContract("BMI", "CAD", EstimandKind.WITHIN_FAMILY_EFFECT, "SD", "log_or", "EUR", "lifetime")
        self.assertFalse(total.is_compatible_for_pooling(cond))
        self.assertFalse(total.is_compatible_for_pooling(within))
        with self.assertRaises(ValueError):
            total.require_compatible(cond)

    def test_ent303_exclusion_restriction_cannot_be_marked_proven(self) -> None:
        with self.assertRaises(ValueError):
            AssumptionEntry("exclusion_restriction", AssumptionState.EMPIRICALLY_SUPPORTED, "Egger p=0.4")
        ledger = AssumptionLedger.default_classical()
        self.assertEqual(ledger.get("exclusion_restriction").state, AssumptionState.UNTESTABLE)  # type: ignore[union-attr]

    def test_confidence_set_topologies_and_ent310(self) -> None:
        bounded = ConfidenceSet.bounded(0.1, 0.5)
        self.assertEqual(bounded.as_finite_interval(), (0.1, 0.5))
        entire = ConfidenceSet.entire_real_line()
        self.assertEqual(entire.kind, ConfidenceSetKind.ENTIRE_REAL_LINE)
        with self.assertRaises(ValueError):
            entire.as_finite_interval()
        disc = ConfidenceSet(
            kind=ConfidenceSetKind.DISCONNECTED,
            intervals=((float("-inf"), -1.0), (2.0, float("inf"))),
        )
        with self.assertRaises(ValueError):
            disc.as_finite_interval()

    def test_experimental_quarantine_nonpromotable(self) -> None:
        ok = ExperimentalResult(result={"x": 1}, method_id="exp.demo", promotable=False)
        self.assertFalse(ok.promotable)
        with self.assertRaises(ValueError):
            ExperimentalResult(result={"x": 1}, method_id="exp.demo", promotable=True)


if __name__ == "__main__":
    unittest.main()
