
"""Load the trained model and predict next-month biome conditions."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from ml.train_model import FEATURES, NUMERIC_FEATURES
from ml.generate_dataset import season_for_month


ROOT = Path(__file__).resolve().parents[1]

# Active baseline model and its matching evaluation report.
MODEL_PATH = ROOT / "data" / "models" / "condition_forecaster.joblib"
METRICS_PATH = ROOT / "reports" / "model_metrics.json"


class EcoWorldPredictor:
    def __init__(self):
        self.bundle = None
        self.model = None
        self.metrics = {}
        self.load()

    def load(self) -> bool:
        """Load the active model and its matching evaluation metrics."""
        if not MODEL_PATH.exists():
            self.bundle = None
            self.model = None
            self.metrics = {}
            return False

        self.bundle = joblib.load(MODEL_PATH)
        self.model = self.bundle["model"]

        if METRICS_PATH.exists():
            self.metrics = json.loads(
                METRICS_PATH.read_text(encoding="utf-8")
            )
        else:
            self.metrics = {}

        return True

    @property
    def ready(self) -> bool:
        return self.model is not None

    def predict_world(self, world) -> dict:
        if not self.ready:
            raise RuntimeError(
                "The ML model has not been trained yet. "
                "Run python -m ml.generate_dataset and "
                "python -m ml.train_model."
            )

        next_month = world.month + 1

        input_season = season_for_month(world.month)
        prediction_season = season_for_month(next_month)

        rows = []
        names = []

        for biome_name, biome in world.biomes.items():
            row = {
                "biome": biome_name,
                "season": input_season,
                "month": world.month,
                "river_water": world.river_water,
            }

            for feature in NUMERIC_FEATURES:
                if feature == "river_water":
                    continue

                row[feature] = biome.get(feature)

            rows.append(row)
            names.append(biome_name)

        frame = pd.DataFrame(rows, columns=FEATURES)

        predictions = self.model.predict(frame)
        probabilities = self.model.predict_proba(frame)
        classes = list(self.model.classes_)

        results = []

        for name, prediction, probability_row in zip(
            names, predictions, probabilities
        ):
            probability_map = {
                str(label): round(float(probability), 4)
                for label, probability in zip(classes, probability_row)
            }

            results.append({
                "biome": name,
                "predicted_condition": str(prediction),
                "confidence": round(
                    float(max(probability_row)), 4
                ),
                "probabilities": probability_map,
            })

        critical_metrics = (
            self.metrics.get("classification_report", {}).get(
                "Critical", {}
            ) or {}
        )

        return {
            "prediction_month": next_month,
            "prediction_season": prediction_season,
            "model_name": self.metrics.get(
                "model_name", "Random Forest Classifier"
            ),
            "model_accuracy": self.metrics.get("accuracy"),
            "model_macro_f1": self.metrics.get("macro_f1"),
            "critical_recall": critical_metrics.get("recall"),
            "predictions": results,
            "disclaimer": (
                "Predictions estimate the next-month condition within "
                "the simplified EcoWorld simulation. They are not "
                "real-world ecological forecasts."
            ),
        }
