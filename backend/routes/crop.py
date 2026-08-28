"""Crop recommendation endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.models import db
from backend.services.validation import validate_numbers
from ml.crop_model import CROP_INFO, recommender

crop_bp = Blueprint("crop", __name__)

NUMERIC_RULES = {
    "N": (0, 300),
    "P": (0, 300),
    "K": (0, 300),
    "ph": (0, 14),
    "temperature": (-10, 60),
    "humidity": (0, 100),
    "rainfall": (0, 1000),
}
OPTIONAL_RULES = {"soil_moisture": (0, 100)}


@crop_bp.post("/recommend")
def recommend():
    payload = request.get_json(silent=True) or {}
    cleaned = validate_numbers(payload, NUMERIC_RULES)
    cleaned.update(validate_numbers(payload, OPTIONAL_RULES, required=False))
    cleaned["season"] = payload.get("season")
    cleaned["location"] = payload.get("location")

    result = recommender.recommend(cleaned)
    result["history_id"] = db.save_crop_prediction(cleaned, result)
    return jsonify(result)


@crop_bp.get("/list")
def crop_list():
    return jsonify([
        {"name": name, **info} for name, info in sorted(CROP_INFO.items())
    ])


@crop_bp.get("/model-info")
def model_info():
    return jsonify({"trained": recommender.is_trained, **recommender.metrics()})
