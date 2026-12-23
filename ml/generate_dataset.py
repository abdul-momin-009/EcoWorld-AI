
"""Generate transparent synthetic training data from the EcoWorld simulator."""
from __future__ import annotations

import argparse
import random
import contextlib
import io
import json
from pathlib import Path

import pandas as pd

from simulation.world import World
from simulation.environment import clamp, check_condition

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "environmental_risk_dataset.csv"

EVENTS = [
    "forest_fire",
    "desert_drought",
    "ocean_pollution",
    "grassland_overgrazing",
    "wetland_drying",
    "mountain_snowmelt",
]

NUMERIC_FEATURES = [
    "temperature", "water_availability", "vegetation_health",
    "wildlife_health", "pollution", "soil_moisture", "water_quality",
    "coral_health", "grass_coverage", "snowpack", "snowfall",
    "water_level", "river_water",
]


def randomise_starting_world(world: World, rng: random.Random) -> None:
    """Vary the simulator baseline to create independent scenarios."""
    for biome in world.biomes.values():
        for key, value in list(biome.items()):
            if key == "condition" or not isinstance(value, (int, float)):
                continue

            spread = 3.0 if key == "temperature" else 16.0
            biome[key] = round(
                clamp(value + rng.uniform(-spread, spread)), 2
            )

        biome["condition"] = check_condition(biome)

    world.base_temperatures = {
        name: data["temperature"]
        for name, data in world.biomes.items()
    }

    world.river_water = round(
        clamp(world.biomes["Mountain"].get("snowpack", 0) * 0.85), 2
    )


def season_for_month(month: int) -> str:
    calendar_month = ((month - 1) % 12) + 1

    if calendar_month in (12, 1, 2):
        return "Winter"
    if calendar_month in (3, 4, 5):
        return "Spring"
    if calendar_month in (6, 7, 8):
        return "Summer"

    return "Autumn"


def generate_dataset(
    runs: int = 400,
    months: int = 12,
    seed: int = 42
) -> pd.DataFrame:
    rng = random.Random(seed)
    records: list[dict] = []

    for run_number in range(runs):
        world = World()
        randomise_starting_world(world, rng)

        for _ in range(months):
            # Capture the current state before the next simulated month.
            start = len(records)

            for biome_name, biome in world.biomes.items():
                row = {
                    "scenario_id": f"scenario_{run_number:04d}",
                    "biome": biome_name,
                    "month": world.month,
                    "season": season_for_month(world.month),
                    "river_water": world.river_water,
                }

                for feature in NUMERIC_FEATURES:
                    if feature != "river_water":
                        row[feature] = biome.get(feature)

                records.append(row)

            # Advance the simulation and optionally trigger a future event.
            world.advance_month()

            future_event = None

            if rng.random() < 0.28:
                future_event = rng.choice(EVENTS)

                with contextlib.redirect_stdout(io.StringIO()):
                    world.trigger_event(future_event)

            for biome in world.biomes.values():
                biome["condition"] = check_condition(biome)

            next_conditions = {
                name: data["condition"]
                for name, data in world.biomes.items()
            }

            for record in records[start:]:
                record["next_month_condition"] = (
                    next_conditions[record["biome"]]
                )
                record["future_event"] = future_event or "none"

    return pd.DataFrame(records)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("--runs", type=int, default=400)
    parser.add_argument("--months", type=int, default=12)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=OUTPUT)

    args = parser.parse_args()

    if args.runs < 20 or args.months < 2:
        raise SystemExit(
            "Use at least 20 runs and 2 months for a useful dataset."
        )

    dataset = generate_dataset(
        runs=args.runs,
        months=args.months,
        seed=args.seed
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(args.output, index=False)

    profile = {
        "dataset_name": "EcoWorld synthetic environmental risk dataset",
        "rows": int(len(dataset)),
        "columns": list(dataset.columns),
        "scenario_count": int(dataset["scenario_id"].nunique()),
        "biome_count": int(dataset["biome"].nunique()),
        "missing_values_by_column": {
            key: int(value)
            for key, value in dataset.isna().sum().items()
        },
        "duplicate_rows": int(dataset.duplicated().sum()),
        "target_distribution": {
            str(key): int(value)
            for key, value in dataset[
                "next_month_condition"
            ].value_counts().items()
        },
        "target_distribution_by_biome": {
            biome: {
                str(label): int(count)
                for label, count in dataset[
                    dataset["biome"] == biome
                ]["next_month_condition"].value_counts().items()
            }
            for biome in sorted(dataset["biome"].unique())
        },
        "generation_seed": int(args.seed),
        "months_per_scenario": int(args.months),
        "future_event_probability_assumption": 0.28,
        "events_included": EVENTS,
        "data_origin": (
            "Synthetic observations generated from the EcoWorld "
            "simulation. Not real-world environmental measurements."
        ),
        "target": (
            "Condition label after one simulated month and a "
            "possible randomly generated environmental event."
        ),
        "feature_leakage_control": (
            "Future event details are stored as metadata but are "
            "excluded from model features."
        ),
    }

    profile_output = args.output.with_name(
        f"{args.output.stem}_profile.json"
    )

    profile_output.parent.mkdir(parents=True, exist_ok=True)
    profile_output.write_text(
        json.dumps(profile, indent=2),
        encoding="utf-8"
    )

    print("\nEcoWorld AI dataset generation complete")
    print("---------------------------------------")
    print(f"Dataset: {args.output}")
    print(f"Profile: {profile_output}")
    print(f"Rows: {len(dataset):,}")
    print(f"Independent scenarios: {dataset['scenario_id'].nunique():,}")
    print(f"Biomes: {dataset['biome'].nunique()}")
    print(f"Months per scenario: {args.months}")
    print(f"Events included: {len(EVENTS)}")

    print("\nTarget distribution:")
    print(
        dataset["next_month_condition"]
        .value_counts()
        .to_string()
    )

    print("\nTarget distribution by biome:")
    print(
        pd.crosstab(
            dataset["biome"],
            dataset["next_month_condition"]
        ).to_string()
    )

    print("\nNote: all records are synthetic outputs from the EcoWorld simulator.")


if __name__ == "__main__":
    main()
