"""Sample weather data service.

The prototype ships with a static CSV so it runs fully offline.  Swap
``load_weather`` for a live provider call to use real forecasts.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
WEATHER_CSV = ROOT / "data" / "weather_data.csv"


def _frame() -> pd.DataFrame:
    if not WEATHER_CSV.exists():
        raise FileNotFoundError(
            f"{WEATHER_CSV} not found. Run `python ml/generate_sample_data.py`."
        )
    return pd.read_csv(WEATHER_CSV)


def locations() -> list[str]:
    return _frame()["location"].tolist()


def load_weather(location: str | None = None) -> dict:
    frame = _frame()
    if location:
        match = frame[frame["location"].str.lower() == location.strip().lower()]
        if match.empty:
            raise ValueError(f"Unknown location '{location}'. Available: {', '.join(locations())}")
        row = match.iloc[0]
    else:
        row = frame.iloc[0]

    record = {key: (value.item() if hasattr(value, "item") else value) for key, value in row.to_dict().items()}
    record["advisory"] = _advisory(record)
    record["source"] = "sample dataset (data/weather_data.csv)"
    return record


def _advisory(record: dict) -> str:
    if record["rain_probability"] >= 70:
        return "Rain is likely - postpone irrigation and spraying."
    if record["temperature"] >= 34 and record["humidity"] < 55:
        return "Hot and dry - crops may need extra water today."
    if record["humidity"] >= 85:
        return "Very humid - watch for fungal leaf diseases."
    return "Normal field conditions for routine operations."


def all_weather() -> list[dict]:
    return [load_weather(location) for location in locations()]
