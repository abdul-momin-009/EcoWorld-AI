
# EcoWorld AI - Decision Validation

from simulation.environment import apply_change


# Approved interventions and the biomes they can affect.
ALLOWED_ACTIONS = {
    "reforestation": {
        "Forest": {
            "vegetation_health": 8,
            "wildlife_health": 2
        }
    },

    "water_conservation": {
        "Desert": {
            "water_availability": 8,
            "soil_moisture": 5
        }
    },

    "pollution_cleanup": {
        "Ocean": {
            "pollution": -8,
            "water_quality": 8
        },
        "Forest": {
            "pollution": -8,
            "vegetation_health": 3
        },
        "Wetland": {
            "pollution": -8,
            "water_quality": 5
        }
    },

    "grassland_restoration": {
        "Grassland": {
            "grass_coverage": 8,
            "vegetation_health": 4
        }
    },

    "wetland_restoration": {
        "Wetland": {
            "water_level": 8,
            "water_availability": 6
        }
    },

    "snowpack_protection": {
        "Mountain": {
            "snowpack": 5
        }
    }
}


def validate_decisions(decisions):

    if not isinstance(decisions, list):
        return []

    validated = []

    for decision in decisions[:3]:

        if not isinstance(decision, dict):
            continue

        action = decision.get("action")
        biome_name = decision.get("biome")
        reason = decision.get("reason")

        # Check that the action exists.
        if action not in ALLOWED_ACTIONS:
            continue

        # Check that the biome is permitted for this action.
        if biome_name not in ALLOWED_ACTIONS[action]:
            continue

        # Check that the reason is valid.
        if not isinstance(reason, str) or not reason.strip():
            continue

        validated.append({
            "action": action,
            "biome": biome_name,
            "changes": ALLOWED_ACTIONS[action][biome_name],
            "reason": reason.strip()
        })

    return validated


def apply_decisions(world, decisions):

    validated = validate_decisions(decisions)

    for decision in validated:

        biome = world.biomes[decision["biome"]]

        for indicator, amount in decision["changes"].items():
            apply_change(biome, indicator, amount)

        print(
            f"AI intervention: {decision['action']} "
            f"in {decision['biome']}"
        )

    return validated
