
# EcoWorld AI - Gemini Agent

import os
import json

from dotenv import load_dotenv
from google import genai

from agent.prompts import build_environment_prompt

import time
from google.genai.errors import ServerError


# Load the private API key from .env.
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


def analyse_world(world):

    if not API_KEY:
        raise ValueError("Gemini API key was not found.")

    # Connect to Gemini.
    client = genai.Client(api_key=API_KEY)

    # Prepare the environmental data.
    prompt = build_environment_prompt(world)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        # Convert Gemini's JSON response into Python data.
        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError("Gemini returned an invalid response.")

        decisions = result.get("decisions", [])

        if not isinstance(decisions, list):
            raise ValueError("Gemini returned invalid decisions.")

        return {
            "summary": result.get("summary", ""),
            "decisions": decisions
        }

    finally:
        client.close()
