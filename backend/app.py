"""AI-Based Smart Farming Assistant - Flask REST API.

Run from the project root:  python -m backend.app
"""
from __future__ import annotations

import os

from flask import Flask, jsonify
from flask_cors import CORS

from backend.models import db
from backend.routes.crop import crop_bp
from backend.routes.disease import disease_bp
from backend.routes.history import history_bp
from backend.routes.irrigation import irrigation_bp
from backend.routes.weather import weather_bp
from backend.services.validation import ValidationError
from ml.crop_model import CROP_INFO, recommender
from ml.disease_model import detector


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db.init_db()

    app.register_blueprint(crop_bp, url_prefix="/api/crop")
    app.register_blueprint(disease_bp, url_prefix="/api/disease")
    app.register_blueprint(irrigation_bp, url_prefix="/api/irrigation")
    app.register_blueprint(weather_bp, url_prefix="/api/weather")
    app.register_blueprint(history_bp, url_prefix="/api/history")

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "crop_model_trained": recommender.is_trained,
            "disease_model_mode": detector.mode,
        })

    @app.get("/api/crops")
    def crops():
        return jsonify([{"name": name, **info} for name, info in sorted(CROP_INFO.items())])

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        return jsonify({"error": "Invalid input", "errors": error.errors}), 400

    @app.errorhandler(FileNotFoundError)
    def handle_missing_artifact(error: FileNotFoundError):
        return jsonify({"error": str(error)}), 503

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(413)
    def handle_too_large(_error):
        return jsonify({"error": "Uploaded file is too large (max 8 MB)."}), 413

    @app.errorhandler(500)
    def handle_server_error(_error):
        return jsonify({"error": "Unexpected server error. Check the backend logs."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "1") == "1",
    )
