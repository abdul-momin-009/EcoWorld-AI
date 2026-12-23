
# EcoWorld AI - Gemini Prompts

import json

from agent.decisions import ALLOWED_ACTIONS


def build_environment_prompt(world):

    # Collect the current state of all six biomes.
    world_data = {
        "month": world.month,
        "river_water": world.river_water,
        "biomes": world.biomes
    }

    # Include permitted actions and their allowed target biomes.
    allowed_actions = {
        action: list(biomes.keys())
        for action, biomes in ALLOWED_ACTIONS.items()
    }

    prompt = f"""
You are the environmental management AI for EcoWorld AI.

EcoWorld AI is a simulated planet containing six interconnected
biomes. Your task is to analyse their environmental conditions
and recommend suitable interventions.

CURRENT WORLD DATA:
{json.dumps(world_data, indent=2)}

PERMITTED INTERVENTIONS AND TARGET BIOMES:
{json.dumps(allowed_actions, indent=2)}

INSTRUCTIONS:

1. Analyse the environmental condition of all six biomes.
2. Identify the most serious environmental problems.
3. Recommend up to three interventions.
4. Only select interventions from the permitted list.
5. Every decision must include the target biome.
6. Only use biome combinations listed under permitted interventions.
7. Give a short explanation for each recommendation.
8. Do not invent environmental measurements.
9. Consider the condition of the whole world, not just one biome.
10. If no intervention is needed, return an empty decisions list.
11. Recommend interventions that directly address the identified
    environmental problems.
12. Do not recommend an intervention for a biome unless the
    permitted list allows that combination.

RETURN FORMAT:

Return a valid JSON object containing:

- summary: A short overview of the world's environmental condition.
- decisions: A list of recommended interventions.

Each decision must contain:

- action: The permitted intervention name.
- biome: The biome that should receive the intervention.
- reason: A short explanation of why it is needed.

IMPORTANT:
You are recommending actions, not applying them.
Python will validate and apply approved interventions.
"""

    return prompt
