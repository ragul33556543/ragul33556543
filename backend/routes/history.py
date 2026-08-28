"""Prediction history endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.models import db

history_bp = Blueprint("history", __name__)


@history_bp.get("")
@history_bp.get("/")
def history():
    try:
        limit = min(max(int(request.args.get("limit", 50)), 1), 500)
    except ValueError:
        limit = 50
    return jsonify(db.get_history(limit))


@history_bp.get("/recent")
def recent():
    return jsonify(db.get_recent_activity(10))
