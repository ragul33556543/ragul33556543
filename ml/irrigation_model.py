"""Rule-based smart irrigation recommendation backed by sample agronomic data."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IRRIGATION_CSV = ROOT / "data" / "irrigation_data.csv"

SOIL_TYPES = ["sandy", "loamy", "clay", "silty"]
CROP_STAGES = ["germination", "vegetative", "flowering", "fruiting", "maturity"]
IRRIGATION_METHODS = [
    "Drip Irrigation",
    "Sprinkler Irrigation",
    "Surface/Flood Irrigation",
    "Furrow Irrigation",
]

# Moisture percentage below which the crop is considered water stressed.
SOIL_PROPERTIES = {
    "sandy": {"critical_moisture": 35, "retention": "low", "infiltration": "fast"},
    "loamy": {"critical_moisture": 30, "retention": "medium", "infiltration": "moderate"},
    "clay": {"critical_moisture": 25, "retention": "high", "infiltration": "slow"},
    "silty": {"critical_moisture": 28, "retention": "medium-high", "infiltration": "moderate"},
}

# Relative water demand of the crop (1.0 = average).
CROP_WATER_FACTOR = {
    "rice": 1.6, "sugarcane": 1.5, "banana": 1.4, "coconut": 1.2,
    "maize": 1.0, "cotton": 1.0, "wheat": 0.9, "potato": 1.0,
    "tomato": 1.0, "onion": 0.9, "chilli": 0.9, "brinjal": 1.0, "groundnut": 0.8,
}

STAGE_FACTOR = {
    "germination": 0.7,
    "vegetative": 1.0,
    "flowering": 1.3,
    "fruiting": 1.2,
    "maturity": 0.6,
}

WATER_SAVING_TIPS = {
    "Drip Irrigation": [
        "Irrigate early morning or late evening to cut evaporation losses.",
        "Check emitters weekly for clogging.",
        "Mulch the root zone to retain moisture longer.",
    ],
    "Sprinkler Irrigation": [
        "Avoid sprinkling during windy hours - drift wastes water.",
        "Keep nozzle pressure uniform across the field.",
        "Do not wet foliage in the evening; it encourages leaf diseases.",
    ],
    "Surface/Flood Irrigation": [
        "Level the field to avoid over-watering low spots.",
        "Use alternate wetting and drying where the crop allows it.",
        "Repair bund leaks before each irrigation.",
    ],
    "Furrow Irrigation": [
        "Use alternate-furrow irrigation to save up to 30% water.",
        "Keep furrow length short on sandy soils.",
        "Mulch between ridges to slow evaporation.",
    ],
}


def _method_from_samples(crop: str, soil_type: str) -> str | None:
    """Most common method for this crop/soil pair in the sample dataset."""
    if not IRRIGATION_CSV.exists():
        return None
    frame = pd.read_csv(IRRIGATION_CSV)
    subset = frame[(frame["crop"] == crop) & (frame["soil_type"] == soil_type)]
    if subset.empty:
        subset = frame[frame["crop"] == crop]
    if subset.empty:
        return None
    return str(subset["irrigation_method"].mode().iloc[0])


def _duration_minutes(method: str, deficit: float, field_size: float, water_factor: float) -> int:
    base = {
        "Drip Irrigation": 45,
        "Sprinkler Irrigation": 35,
        "Surface/Flood Irrigation": 90,
        "Furrow Irrigation": 60,
    }[method]
    minutes = base * (1 + deficit / 100) * water_factor
    minutes *= 1 + min(max(field_size, 0.1), 20) / 20
    return int(round(minutes / 5.0) * 5)


def _frequency(soil_type: str, temperature: float, water_factor: float, irrigation_required: bool) -> str:
    if not irrigation_required:
        return "Re-check soil moisture after 3 days"
    interval = {"sandy": 2.0, "loamy": 3.0, "silty": 3.5, "clay": 4.5}[soil_type]
    if temperature > 34:
        interval -= 1
    if water_factor > 1.2:
        interval -= 0.5
    interval = max(1.0, interval)
    return f"Every {interval:g} day(s)"


def recommend(payload: dict) -> dict:
    crop = str(payload["crop"]).strip().lower()
    soil_type = str(payload["soil_type"]).strip().lower()
    moisture = float(payload["soil_moisture"])
    temperature = float(payload["temperature"])
    humidity = float(payload.get("humidity", 60))
    rainfall = float(payload.get("rainfall_forecast", payload.get("rainfall", 0)))
    stage = str(payload.get("crop_stage", "vegetative")).strip().lower()
    field_size = float(payload.get("field_size", 1))
    current_method = payload.get("current_method")

    if soil_type not in SOIL_PROPERTIES:
        raise ValueError(f"soil_type must be one of {SOIL_TYPES}")
    if stage not in STAGE_FACTOR:
        raise ValueError(f"crop_stage must be one of {CROP_STAGES}")

    soil = SOIL_PROPERTIES[soil_type]
    water_factor = CROP_WATER_FACTOR.get(crop, 1.0) * STAGE_FACTOR[stage]
    critical = soil["critical_moisture"] * water_factor
    deficit = max(0.0, critical - moisture)

    reasons: list[str] = []
    if rainfall >= 25:
        irrigation_required = False
        reasons.append(
            f"Rainfall of about {rainfall:g} mm is forecast, so natural water should meet the crop demand."
        )
    elif moisture >= critical:
        irrigation_required = False
        reasons.append(
            f"Soil moisture {moisture:g}% is above the {critical:.0f}% threshold for {crop} "
            f"on {soil_type} soil at the {stage} stage."
        )
    else:
        irrigation_required = True
        reasons.append(
            f"Soil moisture {moisture:g}% is below the {critical:.0f}% threshold for {crop} "
            f"on {soil_type} soil at the {stage} stage."
        )
        if rainfall < 10:
            reasons.append("Rainfall forecast is low, so no natural recharge is expected.")
        if temperature > 32:
            reasons.append(f"High temperature ({temperature:g}°C) increases evapotranspiration losses.")
        if humidity < 50:
            reasons.append(f"Low humidity ({humidity:g}%) further increases water loss.")

    method = _method_from_samples(crop, soil_type)
    if method is None:
        method = "Drip Irrigation" if soil_type == "sandy" else "Sprinkler Irrigation"
    if soil["infiltration"] == "fast" and method == "Surface/Flood Irrigation":
        method = "Drip Irrigation"
        reasons.append("Flood irrigation is avoided on fast-draining soil because of percolation losses.")

    status = "Irrigate now" if irrigation_required else (
        "Delay irrigation - rain expected" if rainfall >= 25 else "No immediate irrigation needed"
    )

    result = {
        "recommended_method": method,
        "irrigation_required": irrigation_required,
        "status": status,
        "moisture_threshold": round(critical, 1),
        "moisture_deficit": round(deficit, 1),
        "duration_minutes": _duration_minutes(method, deficit, field_size, water_factor) if irrigation_required else 0,
        "frequency": _frequency(soil_type, temperature, water_factor, irrigation_required),
        "next_check": "Tomorrow morning" if irrigation_required else "After 2-3 days",
        "reason": " ".join(reasons),
        "reasons": reasons,
        "soil_profile": {"type": soil_type, **soil},
        "water_saving_tips": WATER_SAVING_TIPS[method],
        "disclaimer": (
            "Rule-based decision support built on sample agronomic data. "
            "Adjust to your own field experience and local advisory."
        ),
    }
    if current_method and current_method != method:
        result["method_change_note"] = (
            f"You currently use {current_method}. Switching to {method} suits {soil_type} soil "
            f"and {crop} better and usually reduces water use."
        )
    return result
