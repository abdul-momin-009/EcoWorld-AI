
# EcoWorld AI - AI Controller

from agent.gemini_agent import analyse_world
from agent.decisions import apply_decisions


def run_ai_cycle(world):

    # 1. Ask Gemini to analyse the current world.
    analysis = analyse_world(world)

    # 2. Retrieve Gemini's recommendations.
    recommendations = analysis.get("decisions", [])

    # 3. Validate and apply approved interventions.
    applied_decisions = apply_decisions(world, recommendations)

    # 4. Return the results.
    return {
        "summary": analysis.get("summary", ""),
        "recommendations": recommendations,
        "applied_decisions": applied_decisions
    }
