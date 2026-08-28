-- Smart Farming Assistant - SQLite schema
-- Applied automatically on backend start (backend/models/db.py).

CREATE TABLE IF NOT EXISTS crop_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at    TEXT    NOT NULL,
    nitrogen      REAL    NOT NULL,
    phosphorus    REAL    NOT NULL,
    potassium     REAL    NOT NULL,
    ph            REAL    NOT NULL,
    soil_moisture REAL,
    temperature   REAL    NOT NULL,
    humidity      REAL    NOT NULL,
    rainfall      REAL    NOT NULL,
    season        TEXT,
    location      TEXT,
    recommended_crop TEXT NOT NULL,
    confidence    REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS disease_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT    NOT NULL,
    image_name  TEXT    NOT NULL,
    crop        TEXT    NOT NULL,
    disease     TEXT    NOT NULL,
    severity    TEXT,
    confidence  REAL    NOT NULL,
    model_mode  TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS irrigation_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at    TEXT    NOT NULL,
    crop          TEXT    NOT NULL,
    soil_type     TEXT    NOT NULL,
    soil_moisture REAL    NOT NULL,
    temperature   REAL,
    crop_stage    TEXT,
    recommended_method TEXT NOT NULL,
    irrigation_required INTEGER NOT NULL,
    duration_minutes    INTEGER
);

CREATE INDEX IF NOT EXISTS idx_crop_history_created_at ON crop_history (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_disease_history_created_at ON disease_history (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_irrigation_history_created_at ON irrigation_history (created_at DESC);
