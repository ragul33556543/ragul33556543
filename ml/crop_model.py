"""Crop recommendation model: training, persistence and inference."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA_CSV = ROOT / "data" / "crop_recommendation.csv"
MODEL_DIR = ROOT / "ml" / "artifacts"
MODEL_PATH = MODEL_DIR / "crop_model.joblib"
METRICS_PATH = MODEL_DIR / "crop_model_metrics.json"

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

CANDIDATE_MODELS = {
    "random_forest": lambda: Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(n_estimators=250, random_state=42)),
    ]),
    "decision_tree": lambda: Pipeline([
        ("scaler", StandardScaler()),
        ("clf", DecisionTreeClassifier(random_state=42)),
    ]),
    "knn": lambda: Pipeline([
        ("scaler", StandardScaler()),
        ("clf", KNeighborsClassifier(n_neighbors=7)),
    ]),
    "svm": lambda: Pipeline([
        ("scaler", StandardScaler()),
        ("clf", SVC(kernel="rbf", C=10, probability=True, random_state=42)),
    ]),
}

# Reference agronomic information shown next to a recommendation.  These are
# general decision-support notes, not a substitute for local expert advice.
CROP_INFO = {
    "rice": {
        "season": "Kharif (June-November)",
        "irrigation_level": "High",
        "fertilizer_category": "Nitrogen rich (Urea + DAP)",
        "cultivation": "Puddled transplanting, 20x15 cm spacing, standing water 2-5 cm during tillering.",
    },
    "wheat": {
        "season": "Rabi (November-March)",
        "irrigation_level": "Medium",
        "fertilizer_category": "Balanced NPK with top-dressed nitrogen",
        "cultivation": "Line sowing at 22 cm rows, 4-6 irrigations at crown root and grain filling stages.",
    },
    "maize": {
        "season": "Kharif / Rabi",
        "irrigation_level": "Medium",
        "fertilizer_category": "Nitrogen rich with zinc supplement",
        "cultivation": "60x20 cm spacing, earthing up at knee-high stage, avoid water stress at tasselling.",
    },
    "cotton": {
        "season": "Kharif (May-October)",
        "irrigation_level": "Medium",
        "fertilizer_category": "Potash rich NPK",
        "cultivation": "90x60 cm spacing, monitor for bollworm, avoid waterlogging.",
    },
    "sugarcane": {
        "season": "Perennial (12-14 months)",
        "irrigation_level": "High",
        "fertilizer_category": "High nitrogen with organic manure",
        "cultivation": "Sett planting in furrows, earthing up at 90-120 days, trash mulching saves water.",
    },
    "groundnut": {
        "season": "Kharif / Summer",
        "irrigation_level": "Low to Medium",
        "fertilizer_category": "Phosphorus rich with gypsum",
        "cultivation": "30x10 cm spacing, gypsum at pegging stage, light irrigation at pod development.",
    },
    "tomato": {
        "season": "Rabi / Summer",
        "irrigation_level": "Medium",
        "fertilizer_category": "Balanced NPK with calcium",
        "cultivation": "60x45 cm spacing, staking recommended, drip + mulch reduces blight risk.",
    },
    "potato": {
        "season": "Rabi (October-February)",
        "irrigation_level": "Medium",
        "fertilizer_category": "Potash rich NPK",
        "cultivation": "60x20 cm ridges, earthing up twice, stop irrigation 10 days before harvest.",
    },
    "onion": {
        "season": "Rabi / Kharif",
        "irrigation_level": "Medium",
        "fertilizer_category": "Sulphur rich NPK",
        "cultivation": "15x10 cm spacing on raised beds, stop irrigation at neck fall.",
    },
    "banana": {
        "season": "Perennial",
        "irrigation_level": "High",
        "fertilizer_category": "High potassium with organic manure",
        "cultivation": "1.8x1.8 m spacing, propping at bunch stage, drip fertigation preferred.",
    },
    "coconut": {
        "season": "Perennial",
        "irrigation_level": "Medium to High",
        "fertilizer_category": "Potash rich with magnesium",
        "cultivation": "7.5x7.5 m spacing, basin irrigation, husk burial conserves moisture.",
    },
    "chilli": {
        "season": "Kharif / Rabi",
        "irrigation_level": "Medium",
        "fertilizer_category": "Balanced NPK with micronutrients",
        "cultivation": "60x45 cm spacing, drip irrigation, monitor thrips and mites.",
    },
    "brinjal": {
        "season": "Year round",
        "irrigation_level": "Medium",
        "fertilizer_category": "Balanced NPK with organic manure",
        "cultivation": "75x60 cm spacing, regular harvest of fruits, watch for shoot and fruit borer.",
    },
}

# Suitability bands used to explain a recommendation to the farmer.
SUITABILITY_RANGES = {
    "ph": (5.5, 7.5),
    "temperature": (15.0, 35.0),
    "humidity": (45.0, 90.0),
    "rainfall": (40.0, 280.0),
}


@dataclass
class TrainingResult:
    best_model: str
    scores: dict[str, float]
    holdout_accuracy: float
    report: str


def load_dataset(csv_path: Path = DATA_CSV) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(
            f"{csv_path} not found. Run `python ml/generate_sample_data.py` first."
        )
    return pd.read_csv(csv_path)


def train(csv_path: Path = DATA_CSV, model_path: Path = MODEL_PATH) -> TrainingResult:
    """Train every candidate model and persist the best one by CV accuracy."""
    frame = load_dataset(csv_path)
    x = frame[FEATURES]
    y = frame["crop"]
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42, stratify=y
    )

    scores: dict[str, float] = {}
    for name, factory in CANDIDATE_MODELS.items():
        scores[name] = float(cross_val_score(factory(), x_train, y_train, cv=5).mean())

    best_name = max(scores, key=scores.get)
    best_model = CANDIDATE_MODELS[best_name]()
    best_model.fit(x_train, y_train)
    predictions = best_model.predict(x_test)
    holdout = float(accuracy_score(y_test, predictions))

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": best_model, "features": FEATURES, "name": best_name}, model_path)
    METRICS_PATH.write_text(
        json.dumps(
            {
                "best_model": best_name,
                "cross_validation_accuracy": scores,
                "holdout_accuracy": holdout,
                "classes": sorted(y.unique().tolist()),
                "dataset": str(csv_path.relative_to(ROOT)),
                "note": "Trained on synthetic demonstration data.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return TrainingResult(
        best_model=best_name,
        scores=scores,
        holdout_accuracy=holdout,
        report=classification_report(y_test, predictions),
    )


class CropRecommender:
    """Loads the trained pipeline and turns raw form input into advice."""

    def __init__(self, model_path: Path = MODEL_PATH):
        self.model_path = model_path
        self._bundle: dict | None = None

    @property
    def is_trained(self) -> bool:
        return self.model_path.exists()

    def _load(self) -> dict:
        if self._bundle is None:
            if not self.is_trained:
                raise FileNotFoundError(
                    "Crop model not trained. Run `python ml/train_crop.py`."
                )
            self._bundle = joblib.load(self.model_path)
        return self._bundle

    @property
    def model_name(self) -> str:
        return self._load()["name"]

    def metrics(self) -> dict:
        if METRICS_PATH.exists():
            return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        return {}

    def recommend(self, payload: dict, top_k: int = 3) -> dict:
        bundle = self._load()
        model = bundle["model"]
        row = pd.DataFrame(
            [[float(payload[feature]) for feature in bundle["features"]]],
            columns=bundle["features"],
        )
        probabilities = model.predict_proba(row)[0]
        classes = list(model.classes_)
        order = np.argsort(probabilities)[::-1]

        crop = classes[order[0]]
        confidence = round(float(probabilities[order[0]]) * 100, 2)
        info = CROP_INFO.get(crop, {})
        soil_score, soil_notes = self._soil_suitability(payload)
        weather_score, weather_notes = self._weather_suitability(payload)

        return {
            "recommended_crop": crop,
            "confidence": confidence,
            "model_used": bundle["name"],
            "alternatives": [
                {"crop": classes[i], "confidence": round(float(probabilities[i]) * 100, 2)}
                for i in order[1 : top_k + 1]
            ],
            "soil_suitability": {"rating": self._band(soil_score), "score": soil_score, "notes": soil_notes},
            "weather_suitability": {"rating": self._band(weather_score), "score": weather_score, "notes": weather_notes},
            "expected_season": info.get("season", "Not available"),
            "cultivation_info": info.get("cultivation", "Not available"),
            "irrigation_level": info.get("irrigation_level", "Not available"),
            "fertilizer_category": info.get("fertilizer_category", "Not available"),
            "explanation": self._explain(crop, payload, confidence),
            "disclaimer": (
                "Decision-support output from a prototype model trained on synthetic data. "
                "Confirm with your local agriculture officer before sowing."
            ),
        }

    @staticmethod
    def _band(score: float) -> str:
        if score >= 80:
            return "Highly suitable"
        if score >= 60:
            return "Suitable"
        if score >= 40:
            return "Marginal"
        return "Poor"

    @staticmethod
    def _range_score(value: float, low: float, high: float) -> float:
        if low <= value <= high:
            return 100.0
        span = high - low
        distance = low - value if value < low else value - high
        return max(0.0, 100.0 - (distance / span) * 160.0)

    def _soil_suitability(self, payload: dict) -> tuple[float, list[str]]:
        ph = float(payload["ph"])
        notes: list[str] = []
        score = self._range_score(ph, *SUITABILITY_RANGES["ph"])
        if ph < 5.5:
            notes.append("Soil is acidic; consider liming before sowing.")
        elif ph > 7.5:
            notes.append("Soil is alkaline; gypsum or organic matter can help.")
        else:
            notes.append("Soil pH is within the general crop-friendly range.")

        for nutrient, low, high in (("N", 40, 120), ("P", 25, 80), ("K", 25, 90)):
            value = float(payload[nutrient])
            if value < low:
                notes.append(f"{nutrient} is low ({value}); plan supplementary fertiliser.")
            elif value > high:
                notes.append(f"{nutrient} is high ({value}); reduce application to avoid imbalance.")
        return round(score, 1), notes

    def _weather_suitability(self, payload: dict) -> tuple[float, list[str]]:
        notes: list[str] = []
        parts = []
        for key in ("temperature", "humidity", "rainfall"):
            value = float(payload[key])
            low, high = SUITABILITY_RANGES[key]
            parts.append(self._range_score(value, low, high))
            if value < low:
                notes.append(f"{key.title()} ({value}) is below the comfortable band {low}-{high}.")
            elif value > high:
                notes.append(f"{key.title()} ({value}) is above the comfortable band {low}-{high}.")
        if not notes:
            notes.append("Temperature, humidity and rainfall are all within workable ranges.")
        return round(float(np.mean(parts)), 1), notes

    @staticmethod
    def _explain(crop: str, payload: dict, confidence: float) -> str:
        return (
            f"{crop.title()} was recommended with {confidence}% confidence because the entered "
            f"soil profile (N={payload['N']}, P={payload['P']}, K={payload['K']}, pH={payload['ph']}) "
            f"and weather conditions (temperature {payload['temperature']}°C, humidity "
            f"{payload['humidity']}%, rainfall {payload['rainfall']} mm) are closest to the "
            f"{crop} samples in the training dataset."
        )


recommender = CropRecommender()
