"""Leaf disease detection endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.models import db
from ml.disease_model import detector

disease_bp = Blueprint("disease", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}
MAX_IMAGE_BYTES = 8 * 1024 * 1024


def _extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


@disease_bp.post("/predict")
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded", "errors": {"image": "Select a leaf image."}}), 400

    upload = request.files["image"]
    if not upload.filename:
        return jsonify({"error": "No image selected", "errors": {"image": "Select a leaf image."}}), 400
    if _extension(upload.filename) not in ALLOWED_EXTENSIONS:
        return jsonify({
            "error": "Unsupported file type",
            "errors": {"image": f"Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS))}."},
        }), 400

    upload.stream.seek(0, 2)
    size = upload.stream.tell()
    upload.stream.seek(0)
    if size > MAX_IMAGE_BYTES:
        return jsonify({
            "error": "Image too large",
            "errors": {"image": "Maximum image size is 8 MB."},
        }), 400

    try:
        result = detector.predict(upload.stream)
    except ValueError as exc:
        return jsonify({"error": str(exc), "errors": {"image": str(exc)}}), 400
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 503

    result["image_name"] = upload.filename
    result["history_id"] = db.save_disease_prediction(upload.filename, result)
    return jsonify(result)


@disease_bp.get("/model-info")
def model_info():
    return jsonify(detector.status())
