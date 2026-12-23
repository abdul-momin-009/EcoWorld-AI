"""Automated checks for the EcoWorld supervised ML component."""
import unittest

import pandas as pd

from ml.predictor import EcoWorldPredictor
from simulation.world import World


class TestEcoWorldML(unittest.TestCase):
    def test_dataset_contains_multiple_scenarios_and_all_classes(self):
        data = pd.read_csv("data/environmental_risk_dataset.csv")
        self.assertGreaterEqual(data["scenario_id"].nunique(), 20)
        self.assertTrue({"Normal", "Warning", "Critical"}.issubset(set(data["next_month_condition"])))
        self.assertEqual(data["river_water"].isna().sum(), 0)

    def test_model_loads_and_predicts_all_biomes(self):
        predictor = EcoWorldPredictor()
        self.assertTrue(predictor.ready)
        result = predictor.predict_world(World())
        self.assertEqual(len(result["predictions"]), 6)
        self.assertEqual(result["prediction_month"], 2)
        for prediction in result["predictions"]:
            self.assertIn(prediction["predicted_condition"], {"Normal", "Warning", "Critical"})
            self.assertGreaterEqual(prediction["confidence"], 0)
            self.assertLessEqual(prediction["confidence"], 1)

    def test_evaluation_uses_separate_scenarios(self):
        import json
        with open("reports/model_metrics.json", encoding="utf-8") as file:
            metrics = json.load(file)
        self.assertEqual(metrics["training_scenarios"] + metrics["testing_scenarios"], metrics["scenario_count"])
        self.assertGreater(metrics["accuracy"], metrics["majority_class_baseline_accuracy"])
        self.assertGreater(metrics["macro_f1"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
