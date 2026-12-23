
from simulation.world import World
from agent.controller import run_ai_cycle

# Create a new simulated world.
world = World()

# Introduce an environmental event.
world.trigger_event("forest_fire")

print("\nWORLD BEFORE AI ANALYSIS")
print("=" * 45)

print("Forest vegetation:", world.biomes["Forest"]["vegetation_health"])
print("Forest pollution:", world.biomes["Forest"]["pollution"])

try:
    # Run the complete AI cycle.
    result = run_ai_cycle(world)

    print("\nGEMINI SUMMARY")
    print("=" * 45)
    print(result["summary"])

    print("\nAPPLIED INTERVENTIONS")
    print("=" * 45)

    for decision in result["applied_decisions"]:
        print("Action:", decision["action"])
        print("Biome:", decision["biome"])

    print("\nWORLD AFTER AI INTERVENTIONS")
    print("=" * 45)

    print("Forest vegetation:", world.biomes["Forest"]["vegetation_health"])
    print("Forest pollution:", world.biomes["Forest"]["pollution"])

    print("\nTotal accepted interventions:", len(result["applied_decisions"]))

except Exception as error:
    print("\nController test failed:")
    print(type(error).__name__, error)
