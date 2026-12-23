
# EcoWorld AI - Environmental Engine

# Keeps environmental indicators within the 0-100 range.
def clamp(value, minimum=0, maximum=100):
    return max(minimum, min(value, maximum))


# Checks the environmental condition of a biome.
def check_condition(biome):

    health_indicators = [
        "vegetation_health",
        "wildlife_health",
        "water_quality",
        "coral_health",
        "grass_coverage"
    ]

    health_values = [
        biome[key]
        for key in health_indicators
        if key in biome
    ]

    pollution = biome.get("pollution", 0)

    # Existing general environmental health checks.
    if any(value <= 20 for value in health_values) or pollution >= 80:
        return "Critical"

    if any(value < 35 for value in health_values) or pollution >= 50:
        return "Warning"

    # Mountain-specific snowpack assessment.
    if "snowpack" in biome:
        snowpack = biome["snowpack"]

        if snowpack <= 20:
            return "Critical"

        if snowpack <= 45:
            return "Warning"

    # Wetland-specific water-level assessment.
    if "water_level" in biome:
        water_level = biome["water_level"]

        if water_level <= 35:
            return "Critical"

        if water_level <= 60:
            return "Warning"

    return "Normal"


# Changes an environmental indicator safely.
def apply_change(biome, indicator, amount):

    if indicator not in biome:
        raise KeyError(f"Unknown environmental indicator: {indicator}")

    if not isinstance(biome[indicator], (int, float)):
        raise TypeError(f"{indicator} must contain a number")

    biome[indicator] = clamp(biome[indicator] + amount)

    biome["condition"] = check_condition(biome)

    return biome


# Allows damaged ecosystems to recover gradually.
def natural_recovery(biome):

    # Vegetation can recover when sufficient water is available.
    if (
        biome.get("water_availability", 0) >= 45
        and biome.get("pollution", 0) < 60
    ):

        if "vegetation_health" in biome:
            biome["vegetation_health"] = clamp(
                biome["vegetation_health"] + 0.5
            )

        if "grass_coverage" in biome:
            biome["grass_coverage"] = clamp(
                biome["grass_coverage"] + 0.7
            )

    # Wildlife gradually recovers when habitat conditions are suitable.
    if (
        biome.get("vegetation_health", 0) >= 50
        and biome.get("pollution", 0) < 60
    ):

        if "wildlife_health" in biome:
            biome["wildlife_health"] = clamp(
                biome["wildlife_health"] + 0.2
            )

    # Water quality gradually improves when pollution is relatively low.
    if (
        "water_quality" in biome
        and biome.get("pollution", 0) < 50
    ):

        biome["water_quality"] = clamp(
            biome["water_quality"] + 0.3
        )

    # Coral recovery requires suitable water temperature and quality.
    if (
        "coral_health" in biome
        and biome.get("temperature", 100) < 29
        and biome.get("water_quality", 0) >= 60
    ):

        biome["coral_health"] = clamp(
            biome["coral_health"] + 0.3
        )

    # Small amounts of pollution gradually clear in suitable conditions.
    if 0 < biome.get("pollution", 0) < 50:

        biome["pollution"] = clamp(
            biome["pollution"] - 0.1
        )

    # Recalculate the biome's condition.
    biome["condition"] = check_condition(biome)

    return biome
