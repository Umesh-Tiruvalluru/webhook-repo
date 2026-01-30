from flask import Flask, render_template, jsonify
from bson.json_util import default
import json

from app.extensions import mongo
from app.routes.webhook import webhook


def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    # MongoDB configuration
    app.config["MONGO_URI"] = "mongodb://localhost:27017/github_events_db"

    # Initialize MongoDB with app
    mongo.init_app(app)

    # Register routes
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/events", methods=["GET"])
    def get_events():
        """Fetch all GitHub events from MongoDB and return as JSON."""
        try:
            # Find all events, sorted by timestamp descending (newest first)
            events = list(
                mongo.db.github_events.find().sort("timestamp", -1)
            )
            # Convert to JSON-serializable format
            response = json.loads(json.dumps(events, default=default))
            return response, 200
        except Exception as e:
            return {"error": str(e)}, 500

    app.register_blueprint(webhook)

    return app
