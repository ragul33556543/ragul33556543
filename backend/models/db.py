"""SQLite storage for prediction history."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "database" / "schema.sql"
DB_PATH = ROOT / "database" / "smart_farming.db"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect(db_path: Path = DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with connect(db_path) as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def save_crop_prediction(payload: dict, result: dict, db_path: Path = DB_PATH) -> int:
    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO crop_history (
                created_at, nitrogen, phosphorus, potassium, ph, soil_moisture,
                temperature, humidity, rainfall, season, location,
                recommended_crop, confidence
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                _now(), payload["N"], payload["P"], payload["K"], payload["ph"],
                payload.get("soil_moisture"), payload["temperature"], payload["humidity"],
                payload["rainfall"], payload.get("season"), payload.get("location"),
                result["recommended_crop"], result["confidence"],
            ),
        )
        return int(cursor.lastrowid)


def save_disease_prediction(image_name: str, result: dict, db_path: Path = DB_PATH) -> int:
    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO disease_history (
                created_at, image_name, crop, disease, severity, confidence, model_mode
            ) VALUES (?,?,?,?,?,?,?)
            """,
            (
                _now(), image_name, result["crop"], result["disease"],
                result["severity"], result["confidence"], result["model_mode"],
            ),
        )
        return int(cursor.lastrowid)


def save_irrigation_prediction(payload: dict, result: dict, db_path: Path = DB_PATH) -> int:
    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO irrigation_history (
                created_at, crop, soil_type, soil_moisture, temperature, crop_stage,
                recommended_method, irrigation_required, duration_minutes
            ) VALUES (?,?,?,?,?,?,?,?,?)
            """,
            (
                _now(), payload["crop"], payload["soil_type"], payload["soil_moisture"],
                payload.get("temperature"), payload.get("crop_stage"),
                result["recommended_method"], int(result["irrigation_required"]),
                result["duration_minutes"],
            ),
        )
        return int(cursor.lastrowid)


def _fetch(table: str, limit: int, db_path: Path) -> list[dict]:
    with connect(db_path) as connection:
        rows = connection.execute(
            f"SELECT * FROM {table} ORDER BY datetime(created_at) DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_history(limit: int = 50, db_path: Path = DB_PATH) -> dict:
    return {
        "crop": _fetch("crop_history", limit, db_path),
        "disease": _fetch("disease_history", limit, db_path),
        "irrigation": _fetch("irrigation_history", limit, db_path),
    }


def get_recent_activity(limit: int = 10, db_path: Path = DB_PATH) -> list[dict]:
    history = get_history(limit, db_path)
    activity: list[dict] = []
    for row in history["crop"]:
        activity.append({
            "type": "crop",
            "created_at": row["created_at"],
            "summary": f"Recommended {row['recommended_crop']} ({row['confidence']}%)",
        })
    for row in history["disease"]:
        activity.append({
            "type": "disease",
            "created_at": row["created_at"],
            "summary": f"{row['disease']} detected ({row['confidence']}%)",
        })
    for row in history["irrigation"]:
        activity.append({
            "type": "irrigation",
            "created_at": row["created_at"],
            "summary": f"{row['recommended_method']} - "
                       f"{'irrigate now' if row['irrigation_required'] else 'no irrigation needed'}",
        })
    activity.sort(key=lambda item: item["created_at"], reverse=True)
    return activity[:limit]
