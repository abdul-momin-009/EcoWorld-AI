
from simulation.world import World
from agent.gemini_agent import analyse_world
from agent.decisions import apply_decisions

# Create a new simulated world.
world = World()

# Introduce an environmental problem.
world.trigger_event("forest_fire")

print("\nSENDING WORLD DATA TO GEMINI...")
print("=" * 45)

try:
    # Ask Gemini to analyse the world.
    result = analyse_world(world)

    print("\nGEMINI ENVIRONMENTAL ANALYSIS")
    print("=" * 45)

    print("\nSummary:")
    print(result["summary"])

    print("\nRecommended interventions:")

    for decision in result["decisions"]:
        print("Action:", decision.get("action"))
        print("Biome:", decision.get("biome"))
        print("Reason:", decision.get("reason"))
        print()

    # Apply validated Gemini recommendations.
    print("\nAPPLYING VALIDATED INTERVENTIONS")
    print("=" * 45)

    applied = apply_decisions(world, result["decisions"])

    print("\nAccepted interventions:", len(applied))

    # Display updated environmental conditions.
    print("\nUPDATED WORLD CONDITIONS")
    print("=" * 45)

    for biome_name, biome in world.biomes.items():
        print(
            biome_name,
            "| Vegetation:", biome["vegetation_health"],
            "| Wildlife:", biome["wildlife_health"],
            "| Pollution:", biome["pollution"]
        )

except Exception as error:
    print("\nGemini test failed:")
    print(type(error).__name__, error)
