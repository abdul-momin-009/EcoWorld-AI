# EcoWorld AI - World Simulation

import copy
import math

from simulation.biomes import BIOMES
from simulation.environment import (
    clamp,
    check_condition,
    apply_change,
    natural_recovery
)


class World:

    MONTH_NAMES = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    SEASON_DETAILS = {
        "Winter": {
            "months": [12, 1, 2],
            "description": (
                "Winter brings cooler conditions across most ecosystems. "
                "Mountain snow and colder temperatures can influence "
                "water availability in connected ecosystems."
            )
        },
        "Spring": {
            "months": [3, 4, 5],
            "description": (
                "Spring is a transition period. Rising temperatures can "
                "support vegetation growth and the recovery of ecosystems."
            )
        },
        "Summer": {
            "months": [6, 7, 8],
            "description": (
                "Summer brings warmer conditions. Higher temperatures "
                "can increase pressure on water supplies and vegetation, "
                "particularly in dry ecosystems."
            )
        },
        "Autumn": {
            "months": [9, 10, 11],
            "description": (
                "Autumn is a cooling transition. Temperatures begin "
                "to decrease, preparing ecosystems for winter conditions."
            )
        }
    }

    BIOME_OUTLOOKS = {
        "Winter": {
            "Mountain": "Colder temperatures and seasonal snow conditions.",
            "Forest": "Lower temperatures and slower vegetation growth.",
            "Desert": "Cooler conditions compared with summer.",
            "Ocean": "Seasonal temperature changes in ocean water.",
            "Grassland": "Cooler conditions and potentially slower plant growth.",
            "Wetland": "Lower temperatures may affect wetland vegetation."
        },
        "Spring": {
            "Mountain": "Gradual warming can contribute to snowmelt.",
            "Forest": "Increasing temperatures can support vegetation growth.",
            "Desert": "Warming conditions may increase water demand.",
            "Ocean": "Seasonal water temperature changes continue.",
            "Grassland": "Warmer conditions can support grass growth.",
            "Wetland": "Seasonal warming can support vegetation recovery."
        },
        "Summer": {
            "Mountain": "Warmer temperatures can reduce snowpack over time.",
            "Forest": "Higher temperatures can increase pressure on water supplies.",
            "Desert": "High temperatures can increase drought pressure.",
            "Ocean": "Warmer water temperatures can affect marine ecosystems.",
            "Grassland": "Higher temperatures can increase soil moisture pressure.",
            "Wetland": "Higher temperatures can increase evaporation pressure."
        },
        "Autumn": {
            "Mountain": "Cooling temperatures prepare the ecosystem for winter.",
            "Forest": "Cooling conditions can slow vegetation growth.",
            "Desert": "Temperatures begin to decrease after summer.",
            "Ocean": "Ocean temperatures gradually respond to seasonal cooling.",
            "Grassland": "Cooling conditions can slow grass growth.",
            "Wetland": "Seasonal cooling affects wetland vegetation."
        }
    }

    # Monthly environmental changes for each season.
    # These are simplified simulation values, not real-world measurements.
    SEASONAL_INDICATOR_CHANGES = {
        "Winter": {
            "Mountain": {"snowfall": 1.0, "snowpack": 1.0},
            "Forest": {"soil_moisture": -0.2, "vegetation_health": -0.2},
            "Desert": {"soil_moisture": 0.4, "water_availability": 0.2},
            "Ocean": {},
            "Grassland": {
                "soil_moisture": 0.2,
                "vegetation_health": -0.2,
                "grass_coverage": -0.2
            },
            "Wetland": {
                "water_level": 0.2,
                "water_availability": 0.2,
                "vegetation_health": -0.2
            }
        },
        "Spring": {
            "Mountain": {"snowfall": 0.3, "snowpack": 0.5},
            "Forest": {"soil_moisture": 0.6, "vegetation_health": 0.5},
            "Desert": {"soil_moisture": -0.2, "water_availability": -0.1},
            "Ocean": {},
            "Grassland": {
                "soil_moisture": 0.4,
                "vegetation_health": 0.6,
                "grass_coverage": 0.6
            },
            "Wetland": {
                "water_level": 0.4,
                "water_availability": 0.4,
                "vegetation_health": 0.4
            }
        },
        "Summer": {
            "Mountain": {"snowfall": -1.0, "snowpack": -1.0},
            "Forest": {"soil_moisture": -0.2, "vegetation_health": 0.1},
            "Desert": {"soil_moisture": -0.6, "water_availability": -0.3},
            "Ocean": {},
            "Grassland": {
                "soil_moisture": -0.8,
                "vegetation_health": 0.1,
                "grass_coverage": 0.1
            },
            "Wetland": {
                "water_level": -0.4,
                "water_availability": -0.4,
                "vegetation_health": 0.1
            }
        },
        "Autumn": {
            "Mountain": {"snowfall": -0.3, "snowpack": -0.5},
            "Forest": {"soil_moisture": -0.2, "vegetation_health": -0.4},
            "Desert": {"soil_moisture": 0.4, "water_availability": 0.2},
            "Ocean": {},
            "Grassland": {
                "soil_moisture": 0.2,
                "vegetation_health": -0.5,
                "grass_coverage": -0.5
            },
            "Wetland": {
                "water_level": -0.2,
                "water_availability": -0.2,
                "vegetation_health": -0.3
            }
        }
    }

    def __init__(self):
        self.biomes = copy.deepcopy(BIOMES)
        self.month = 1
        self.base_temperatures = {
            name: biome["temperature"]
            for name, biome in self.biomes.items()
        }
        mountain = self.biomes["Mountain"]
        self.river_water = clamp(mountain["snowpack"] * 0.85)
        self.event_history = []

    def get_season_info(self):
        calendar_month = ((self.month - 1) % 12) + 1
        month_name = self.MONTH_NAMES[calendar_month - 1]
        season = next(
            name for name, details in self.SEASON_DETAILS.items()
            if calendar_month in details["months"]
        )
        return {
            "month": self.month,
            "calendar_month": calendar_month,
            "month_name": month_name,
            "season": season,
            "description": self.SEASON_DETAILS[season]["description"],
            "biome_outlook": self.BIOME_OUTLOOKS[season],
            "simulation_note": (
                "Seasonal temperature and selected environmental "
                "indicators are adjusted gradually by the simulation. "
                "These are simplified educational models, not real-world "
                "environmental measurements."
            )
        }

    def update_season(self):
        calendar_month = ((self.month - 1) % 12) + 1
        season = next(
            name for name, details in self.SEASON_DETAILS.items()
            if calendar_month in details["months"]
        )
        temperature_amplitudes = {
            "Mountain": 5,
            "Forest": 4,
            "Desert": 6,
            "Ocean": 2,
            "Grassland": 5,
            "Wetland": 4
        }
        for name, biome in self.biomes.items():
            base_temperature = self.base_temperatures[name]
            amplitude = temperature_amplitudes[name]
            seasonal_change = amplitude * math.sin(
                2 * math.pi * (calendar_month - 4) / 12
            )
            biome["temperature"] = round(base_temperature + seasonal_change, 2)
        self.apply_seasonal_environmental_changes(season)

    def apply_seasonal_environmental_changes(self, season):
        seasonal_changes = self.SEASONAL_INDICATOR_CHANGES[season]
        for biome_name, indicator_changes in seasonal_changes.items():
            biome = self.biomes[biome_name]
            for indicator, amount in indicator_changes.items():
                if indicator not in biome:
                    continue
                biome[indicator] = round(clamp(biome[indicator] + amount), 2)

    def update_connections(self):
        mountain = self.biomes["Mountain"]
        forest = self.biomes["Forest"]
        desert = self.biomes["Desert"]
        ocean = self.biomes["Ocean"]
        grassland = self.biomes["Grassland"]
        wetland = self.biomes["Wetland"]

        target_river_water = clamp(mountain["snowpack"] * 0.85)
        self.river_water += (target_river_water - self.river_water) * 0.15

        forest_target = clamp(25 + self.river_water * 0.65)
        forest["water_availability"] += (
            forest_target - forest["water_availability"]
        ) * 0.12
        forest["soil_moisture"] += (
            forest["water_availability"] - forest["soil_moisture"]
        ) * 0.10

        wetland_target = clamp(20 + self.river_water * 0.85)
        wetland["water_availability"] += (
            wetland_target - wetland["water_availability"]
        ) * 0.12
        wetland["water_level"] += (
            wetland["water_availability"] - wetland["water_level"]
        ) * 0.10

        grassland_soil_target = clamp(
            30 + forest["vegetation_health"] * 0.45
        )
        grassland["soil_moisture"] += (
            grassland_soil_target - grassland["soil_moisture"]
        ) * 0.05

        desert_soil_target = clamp(
            10 + grassland["vegetation_health"] * 0.25
        )
        desert["soil_moisture"] += (
            desert_soil_target - desert["soil_moisture"]
        ) * 0.03

        wetland_quality_target = clamp(
            30 + ocean["water_quality"] * 0.65
        )
        wetland["water_quality"] += (
            wetland_quality_target - wetland["water_quality"]
        ) * 0.04

        connected_biomes = [forest, desert, grassland, wetland]
        for biome in connected_biomes:
            for indicator in [
                "water_availability", "soil_moisture",
                "water_level", "water_quality"
            ]:
                if indicator in biome:
                    biome[indicator] = round(clamp(biome[indicator]), 2)
        self.river_water = round(clamp(self.river_water), 2)

    def recover_world(self):
        for biome in self.biomes.values():
            natural_recovery(biome)

    def trigger_event(self, event_name):
        events = {
            "forest_fire": [
                ("Forest", "vegetation_health", -35),
                ("Forest", "wildlife_health", -15),
                ("Forest", "pollution", 15),
                ("Wetland", "water_quality", -10)
            ],
            "desert_drought": [
                ("Desert", "water_availability", -20),
                ("Desert", "soil_moisture", -15),
                ("Desert", "vegetation_health", -15)
            ],
            "ocean_pollution": [
                ("Ocean", "pollution", 35),
                ("Ocean", "water_quality", -25),
                ("Ocean", "wildlife_health", -15)
            ],
            "grassland_overgrazing": [
                ("Grassland", "grass_coverage", -30),
                ("Grassland", "vegetation_health", -20),
                ("Grassland", "soil_moisture", -10)
            ],
            "wetland_drying": [
                ("Wetland", "water_level", -30),
                ("Wetland", "water_availability", -25),
                ("Wetland", "vegetation_health", -15),
                ("Wetland", "wildlife_health", -15)
            ],
            "mountain_snowmelt": [
                ("Mountain", "snowpack", -55),
                ("Mountain", "snowfall", -20)
            ]
        }

        if event_name not in events:
            raise ValueError(f"Unknown event: {event_name}")

        for biome_name, indicator, amount in events[event_name]:
            biome = self.biomes[biome_name]
            apply_change(biome, indicator, amount)

        self.event_history.append({
            "month": self.month,
            "event": event_name
        })

        for biome in self.biomes.values():
            biome["condition"] = check_condition(biome)

        print(f"Environmental event triggered: {event_name}")

    def advance_month(self):
        self.month += 1
        self.update_season()
        self.update_connections()
        self.recover_world()
        for biome in self.biomes.values():
            biome["condition"] = check_condition(biome)
        return self.biomes

    def display_world(self):
        season_info = self.get_season_info()
        print(
            f"\nEcoWorld AI - {season_info['month_name']} "
            f"({season_info['season']})"
        )
        print("-" * 45)
        for name, biome in self.biomes.items():
            print(f"\n{name}")
            print(f"  Temperature: {biome['temperature']} C")
            print(f"  Water availability: {biome['water_availability']}")
            print(f"  Vegetation health: {biome['vegetation_health']}")
            print(f"  Wildlife health: {biome['wildlife_health']}")
            print(f"  Pollution: {biome['pollution']}")
            print(f"  Condition: {biome['condition']}")
        print(f"\nRiver water index: {self.river_water}")
        print("\nEnvironmental event history:")
        if self.event_history:
            for event in self.event_history:
                print(event)
        else:
            print("No events recorded.")