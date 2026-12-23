
from simulation.world import World
from agent.decisions import apply_decisions

world = World()

test_decisions = [
    {
        "action": "pollution_cleanup",
        "biome": "Forest",
        "reason": "Forest pollution is elevated."
    },
    {
        "action": "pollution_cleanup",
        "biome": "Ocean",
        "reason": "Ocean pollution needs attention."
    },
    {
        "action": "reforestation",
        "biome": "Ocean",
        "reason": "This combination should be rejected."
    }
]

print("BEFORE INTERVENTIONS")
print("Forest pollution:", world.biomes["Forest"]["pollution"])
print("Ocean pollution:", world.biomes["Ocean"]["pollution"])

applied = apply_decisions(world, test_decisions)

print("\nAFTER INTERVENTIONS")
print("Forest pollution:", world.biomes["Forest"]["pollution"])
print("Ocean pollution:", world.biomes["Ocean"]["pollution"])

print("\nAccepted decisions:", len(applied))
