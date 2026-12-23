"""Unit tests for PulseGuard AI ML engine."""

import unittest

from ml_engine import BurnoutModel, DEFAULT_COHORT


class TestBurnoutModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model = BurnoutModel.train_default(seed=42)

    def test_holdout_metrics_are_strong(self) -> None:
        metrics = self.model.metrics
        self.assertGreaterEqual(metrics["accuracy"], 0.80)
        self.assertGreaterEqual(metrics["roc_auc"], 0.85)
        self.assertGreaterEqual(metrics["f1_score"], 0.75)

    def test_high_stress_vs_healthy_profile(self) -> None:
        high_stress = {
            "weekly_hours": 68,
            "late_night_sessions": 5,
            "meeting_hours": 18,
            "sleep_hours": 4.8,
            "context_switches": 15,
            "days_since_break": 22,
        }
        healthy = {
            "weekly_hours": 38,
            "late_night_sessions": 0,
            "meeting_hours": 6,
            "sleep_hours": 8.0,
            "context_switches": 3,
            "days_since_break": 2,
        }
        res_high = self.model.predict_and_explain(high_stress)
        res_low = self.model.predict_and_explain(healthy)

        self.assertEqual(res_high["risk_tier"], "High")
        self.assertEqual(res_low["risk_tier"], "Low")
        self.assertGreater(res_high["risk_score"], res_low["risk_score"])
        self.assertTrue(0.0 <= res_high["probability"] <= 1.0)

    def test_cohort_profiles_predict_cleanly(self) -> None:
        for member in DEFAULT_COHORT:
            res = self.model.predict_and_explain(member)
            self.assertIn(res["risk_tier"], {"Low", "Moderate", "High"})
            self.assertEqual(len(res["attributions"]), 6)
            self.assertGreaterEqual(len(res["recommendations"]), 1)


if __name__ == "__main__":
    unittest.main()
