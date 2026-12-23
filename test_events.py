
from simulation.world import World

events = {
    "forest_fire": ("Forest", "vegetation_health"),
    "desert_drought": ("Desert", "water_availability"),
    "ocean_pollution": ("Ocean", "water_quality"),
    "grassland_overgrazing": ("Grassland", "grass_coverage"),
    "wetland_drying": ("Wetland", "water_level")
}

print("ECOWORLD AI - EVENT TESTS")
print("=" * 45)

for event, (biome_name, indicator) in events.items():

    world = World()

    before = world.biomes[biome_name][indicator]

    world.trigger_event(event)

    after = world.biomes[biome_name][indicator]

    changed = before != after

    print(
        f"{event}: {before} -> {after} "
        f"| Changed: {changed}"
    )

print("\nAll event tests completed.")
