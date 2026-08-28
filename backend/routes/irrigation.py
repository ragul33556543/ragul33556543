"""Smart irrigation endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.models import db
from backend.services.validation import validate_choice, validate_numbers
from ml.crop_model import CROP_INFO
from ml.irrigation_model import CROP_STAGES, IRRIGATION_METHODS, SOIL_TYPES
from ml.irrigation_model import recommend as run_recommendation

irrigation_bp = Blueprint("irrigation", __name__)

NUMERIC_RULES = {
    "soil_moisture": (0, 100),
    "temperature": (-10, 60),
}
OPTIONAL_RULES = {
    "humidity": (0, 100),
    "rainfall_forecast": (0, 1000),
    "field_size": (0.01, 1000),
}


@irrigation_bp.post("/recommend")
def recommend():
    payload = request.get_json(silent=True) or {}
    cleaned = validate_numbers(payload, NUMERIC_RULES)
    cleaned.update(validate_numbers(payload, OPTIONAL_RULES, required=False))
    cleaned["crop"] = validate_choice(payload, "crop", sorted(CROP_INFO))
    cleaned["soil_type"] = validate_choice(payload, "soil_type", SOIL_TYPES)
    cleaned["crop_stage"] = validate_choice(payload, "crop_stage", CROP_STAGES, default="vegetative")
    cleaned["current_method"] = payload.get("current_method")

    result = run_recommendation(cleaned)
    result["history_id"] = db.save_irrigation_prediction(cleaned, result)
    return jsonify(result)


@irrigation_bp.get("/options")
def options():
    return jsonify({
        "crops": sorted(CROP_INFO),
        "soil_types": SOIL_TYPES,
        "crop_stages": CROP_STAGES,
        "irrigation_methods": IRRIGATION_METHODS,
    })
