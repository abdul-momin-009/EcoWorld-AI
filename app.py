
from flask import Flask, jsonify, request
from flask_cors import CORS

from simulation.world import World
from agent.controller import run_ai_cycle
from ml.predictor import EcoWorldPredictor

app = Flask(__name__)

# Restrict development API access to the local React frontend.
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    }
)

# One persistent simulation instance while Flask is running.
world = World()
ml_predictor = EcoWorldPredictor()


def get_world_data():
    """Return the current EcoWorld simulation state."""

    return {
        "month": world.month,

        # Seasonal information
        "season_info": world.get_season_info(),

        # Environmental data
        "river_water": world.river_water,
        "biomes": world.biomes,
        "event_history": world.event_history
    }


@app.route("/api/world", methods=["GET"])
def get_world():
    """Retrieve the current world state."""

    return jsonify(get_world_data())


@app.route("/api/event", methods=["POST"])
def trigger_environmental_event():
    """Trigger an environmental event from the dashboard."""

    data = request.get_json(silent=True) or {}
    event_name = data.get("event")

    if not isinstance(event_name, str) or not event_name.strip():
        return jsonify({
            "success": False,
            "error": "A valid environmental event is required."
        }), 400

    try:
        world.trigger_event(event_name)

        return jsonify({
            "success": True,
            "message": "Environmental event triggered successfully.",
            "world": get_world_data()
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Environmental event failed")

        return jsonify({
            "success": False,
            "error": "The environmental event could not be completed."
        }), 500


@app.route("/api/ml/status", methods=["GET"])
def ml_status():
    """Report whether the supervised learning model is available."""
    ml_predictor.load()
    return jsonify({
        "ready": ml_predictor.ready,
        "model_name": (ml_predictor.metrics or {}).get("model_name"),
        "metrics": ml_predictor.metrics or {},
        "message": (
            "The next-month condition model is ready."
            if ml_predictor.ready
            else "The ML model has not been trained. Run the dataset and training commands."
        )
    })


@app.route("/api/ml/predict", methods=["POST"])
def predict_next_month():
    """Predict the next month's simulated condition for each biome."""
    try:
        ml_predictor.load()
        result = ml_predictor.predict_world(world)
        return jsonify({"success": True, **result})
    except RuntimeError as error:
        return jsonify({"success": False, "error": str(error)}), 503
    except Exception:
        app.logger.exception("ML prediction failed")
        return jsonify({"success": False, "error": "The ML prediction could not be completed."}), 500


@app.route("/api/analyse", methods=["POST"])
def analyse_world():
    """Analyse the world using Gemini and validated Python decisions."""

    try:
        result = run_ai_cycle(world)

        return jsonify({
            "success": True,
            "summary": result["summary"],
            "recommendations": result["recommendations"],
            "applied_decisions": result["applied_decisions"],
            "world": get_world_data()
        })

    except Exception:
        app.logger.exception("AI analysis failed")

        return jsonify({
            "success": False,
            "error": "AI analysis failed. Check the backend logs."
        }), 500


@app.route("/api/advance", methods=["POST"])
def advance_simulation():
    """Advance the simulation by one month."""

    try:
        world.advance_month()

        return jsonify({
            "success": True,
            "message": "Simulation advanced successfully.",
            "world": get_world_data()
        })

    except Exception:
        app.logger.exception("Simulation advancement failed")

        return jsonify({
            "success": False,
            "error": "The simulation could not advance."
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
