import unittest
from pathlib import Path

from optimizer import load_csv, optimize, summarize
from actions import (
    suggest_airflow_rebalance,
    suggest_consolidation,
    suggest_hotspot_action,
    suggest_setpoint_adjustment,
)

SAMPLE = Path(__file__).with_name("sample_data.csv")


class TestCoolingOptimizer(unittest.TestCase):
    def test_load_csv(self):
        df = load_csv(SAMPLE)
        self.assertIn("power", df["metric"].unique())
        self.assertIn("temperature", df["metric"].unique())
        self.assertEqual(len(df["rack_id"].unique()), 4)

    def test_summarize(self):
        df = load_csv(SAMPLE)
        summary = summarize(df)
        self.assertIn("rack_power", summary)
        self.assertIn("rack_temp", summary)
        self.assertIn("aisle_temp", summary)
        self.assertGreater(summary["total_power"], 0)

    def test_setpoint_suggestion(self):
        rec = suggest_setpoint_adjustment({"a": 24.0}, safe_max=27.0, current_setpoint=22.0)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["type"], "raise_setpoint")

    def test_consolidation_suggestion(self):
        rec = suggest_consolidation({"r1": 100, "r2": 100, "r3": 10, "r4": 15}, avg_power=56)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["type"], "consolidate_workloads")

    def test_hotspot_action(self):
        rec = suggest_hotspot_action({"r1": 28.0}, safe_max=27.0)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["type"], "hotspot_rebalance")

    def test_airflow_rebalance(self):
        rec = suggest_airflow_rebalance({"a": 20.0, "b": 25.0}, imbalance_threshold=2.0)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["type"], "airflow_rebalance")

    def test_optimize_end_to_end(self):
        report = optimize(SAMPLE, output_path=None)
        self.assertIn("summary", report)
        self.assertIn("recommendations", report)


if __name__ == "__main__":
    unittest.main()
