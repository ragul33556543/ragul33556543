"""Weather endpoints backed by the sample dataset."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.services import weather_service

weather_bp = Blueprint("weather", __name__)


@weather_bp.get("")
@weather_bp.get("/")
def current():
    location = request.args.get("location")
    try:
        return jsonify(weather_service.load_weather(location))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404


@weather_bp.get("/locations")
def locations():
    return jsonify(weather_service.locations())


@weather_bp.get("/all")
def all_locations():
    return jsonify(weather_service.all_weather())
