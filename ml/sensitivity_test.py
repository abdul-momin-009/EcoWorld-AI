"""Check whether EcoWorld events and seasonal advancement affect ML forecasts.

Run from the EcoWorld-AI project root:
    python -m ml.sensitivity_test

All tests use fresh World instances so each event is compared with the same baseline.
The results are synthetic simulation checks, not real-world ecological validation.
"""
from __future__ import annotations

import json
from pathlib import Path

from ml.predictor import EcoWorldPredictor
from simulation.world import World

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "ml_sensitivity_test.json"
EVENTS = [
    "forest_fire",
    "desert_drought",
    "ocean_pollution",
    "grassland_overgrazing",
    "wetland_drying",
]


def prediction_map(predictor: EcoWorldPredictor, world: World) -> dict:
    result = predictor.predict_world(world)
    return {item["biome"]: item for item in result["predictions"]}


def probability_delta(before: dict, after: dict) -> dict:
    labels = sorted(set(before["probabilities"]) | set(after["probabilities"]))
    return {
        label: round(
            (after["probabilities"].get(label, 0.0)
             - before["probabilities"].get(label, 0.0)) * 100,
            2,
        )
        for label in labels
    }


def main() -> None:
    predictor = EcoWorldPredictor()
    if not predictor.ready:
        raise SystemExit("Model unavailable. Train it first with: python -m ml.train_model")

    baseline_world = World()
    baseline = prediction_map(predictor, baseline_world)
    report = {
        "model": "Random Forest Classifier",
        "data_note": "All scenarios are synthetic EcoWorld simulation states.",
        "baseline_month": baseline_world.month,
        "baseline_season": baseline_world.get_season_info()["season"],
        "event_tests": [],
        "seasonal_tests": [],
    }

    for event in EVENTS:
        world = World()
        world.trigger_event(event)
        after = prediction_map(predictor, world)
        target_biome = {
            "forest_fire": "Forest",
            "desert_drought": "Desert",
            "ocean_pollution": "Ocean",
            "grassland_overgrazing": "Grassland",
            "wetland_drying": "Wetland",
        }[event]
        before_item = baseline[target_biome]
        after_item = after[target_biome]
        deltas = probability_delta(before_item, after_item)
        report["event_tests"].append({
            "event": event,
            "affected_biome": target_biome,
            "before_prediction": before_item["predicted_condition"],
            "after_prediction": after_item["predicted_condition"],
            "before_confidence_percent": round(before_item["confidence"] * 100, 2),
            "after_confidence_percent": round(after_item["confidence"] * 100, 2),
            "probability_change_percentage_points": deltas,
            "forecast_changed": before_item["predicted_condition"] != after_item["predicted_condition"],
            "probabilities_changed": any(value != 0 for value in deltas.values()),
        })

    world = World()
    previous = prediction_map(predictor, world)
    for _ in range(12):
        world.advance_month()
        current = prediction_map(predictor, world)
        biome_changes = {}
        for biome, item in current.items():
            deltas = probability_delta(previous[biome], item)
            if any(value != 0 for value in deltas.values()):
                biome_changes[biome] = deltas
        report["seasonal_tests"].append({
            "simulation_month": world.month,
            "season": world.get_season_info()["season"],
            "biomes_with_probability_changes": sorted(biome_changes),
            "probability_changes_percentage_points": biome_changes,
            "any_probability_changed": bool(biome_changes),
            "predicted_conditions": {
                biome: item["predicted_condition"] for biome, item in current.items()
            },
        })
        previous = current

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("EcoWorld ML sensitivity tests complete")
    print("Environmental event response:")
    for item in report["event_tests"]:
        print(
            f"  {item['event']}: {item['affected_biome']} "
            f"{item['before_prediction']} -> {item['after_prediction']}; "
            f"probabilities changed={item['probabilities_changed']}"
        )
    print("Seasonal advancement:")
    for item in report["seasonal_tests"]:
        print(
            f"  Month {item['simulation_month']} ({item['season']}): "
            f"{len(item['biomes_with_probability_changes'])}/6 biome forecasts changed"
        )
    print(f"Detailed results saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
