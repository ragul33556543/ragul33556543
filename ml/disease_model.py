"""Leaf disease detection.

Two execution paths are supported:

* **Trained CNN** - a Keras model produced by ``python -m ml.train_disease``.
  Used automatically when TensorFlow is installed and the artifact exists.
* **Demo classifier** - a small colour/texture based scikit-learn model trained
  on the synthetic demo images.  It is clearly reported as ``demo`` in the API
  response so nobody mistakes it for a validated diagnostic model.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
ARTIFACT_DIR = ROOT / "ml" / "artifacts"
CNN_PATH = ARTIFACT_DIR / "disease_cnn.keras"
DEMO_PATH = ARTIFACT_DIR / "disease_demo.joblib"
LABELS_PATH = ARTIFACT_DIR / "disease_labels.json"
METRICS_PATH = ARTIFACT_DIR / "disease_metrics.json"

IMAGE_SIZE = (128, 128)

CLASS_NAMES = [
    "healthy",
    "pepper_bacterial_spot",
    "potato_early_blight",
    "potato_late_blight",
    "tomato_early_blight",
    "tomato_late_blight",
    "tomato_leaf_mold",
]

DISEASE_INFO = {
    "healthy": {
        "crop": "General",
        "display_name": "Healthy leaf",
        "severity": "None",
        "prevention": [
            "Continue the current spacing and irrigation schedule.",
            "Scout the field weekly for early symptoms.",
        ],
        "treatment": [
            "No treatment required. Maintain balanced nutrition.",
        ],
    },
    "tomato_early_blight": {
        "crop": "Tomato",
        "display_name": "Tomato Early Blight",
        "severity": "Moderate",
        "prevention": [
            "Remove heavily affected lower leaves.",
            "Avoid overhead irrigation that keeps leaves wet.",
            "Maintain proper spacing for air movement.",
            "Rotate with a non-solanaceous crop next season.",
        ],
        "treatment": [
            "Mulch the beds to stop soil splash onto leaves.",
            "Follow locally approved protective fungicide guidance.",
        ],
    },
    "tomato_late_blight": {
        "crop": "Tomato",
        "display_name": "Tomato Late Blight",
        "severity": "High",
        "prevention": [
            "Destroy infected plant debris away from the field.",
            "Avoid irrigation during cool, damp evenings.",
            "Use certified disease-free seedlings.",
        ],
        "treatment": [
            "Act quickly - late blight spreads fast in humid weather.",
            "Consult the local agriculture office for an approved spray schedule.",
        ],
    },
    "tomato_leaf_mold": {
        "crop": "Tomato",
        "display_name": "Tomato Leaf Mold",
        "severity": "Moderate",
        "prevention": [
            "Improve ventilation, especially inside polyhouses.",
            "Keep relative humidity below 85% where possible.",
        ],
        "treatment": [
            "Prune dense foliage and remove affected leaves.",
            "Follow approved fungicide guidance if spread continues.",
        ],
    },
    "potato_early_blight": {
        "crop": "Potato",
        "display_name": "Potato Early Blight",
        "severity": "Moderate",
        "prevention": [
            "Maintain balanced nitrogen; weak plants are affected first.",
            "Practise 2-3 year crop rotation.",
        ],
        "treatment": [
            "Remove affected foliage and avoid leaf wetness.",
            "Follow approved protective spray guidance.",
        ],
    },
    "potato_late_blight": {
        "crop": "Potato",
        "display_name": "Potato Late Blight",
        "severity": "High",
        "prevention": [
            "Use healthy, certified seed tubers.",
            "Earth up ridges well to protect tubers.",
        ],
        "treatment": [
            "Remove and destroy infected plants immediately.",
            "Seek expert advice the same day - losses escalate quickly.",
        ],
    },
    "pepper_bacterial_spot": {
        "crop": "Pepper / Chilli",
        "display_name": "Pepper Bacterial Spot",
        "severity": "Moderate",
        "prevention": [
            "Use disease-free seed and treated nursery beds.",
            "Avoid working in the field when foliage is wet.",
        ],
        "treatment": [
            "Remove affected leaves and improve drainage.",
            "Copper-based sprays are commonly advised - confirm locally.",
        ],
    },
}

DISCLAIMER = (
    "Prototype output. This system does not replace an agricultural expert - "
    "confirm every diagnosis with your local plant-protection officer before "
    "applying any chemical."
)


def load_image(source) -> Image.Image:
    """Open and validate an uploaded image."""
    try:
        image = Image.open(source)
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Uploaded file is not a readable image.") from exc
    return image.convert("RGB")


def preprocess(image: Image.Image) -> np.ndarray:
    """Resize to the model input size and normalise to 0-1."""
    resized = image.resize(IMAGE_SIZE)
    return np.asarray(resized, dtype="float32") / 255.0


def color_features(image: Image.Image) -> np.ndarray:
    """Compact colour/texture descriptor used by the demo classifier."""
    array = preprocess(image)
    channels = [array[..., i] for i in range(3)]
    features: list[float] = []
    for channel in channels:
        features.extend([
            float(channel.mean()),
            float(channel.std()),
            float(np.percentile(channel, 10)),
            float(np.percentile(channel, 90)),
        ])
    red, green, blue = channels
    features.extend([
        float((green - red).mean()),
        float((green - blue).mean()),
        float(np.abs(np.diff(array.mean(axis=2), axis=0)).mean()),
        float(np.abs(np.diff(array.mean(axis=2), axis=1)).mean()),
    ])
    histogram, _ = np.histogram(array.mean(axis=2), bins=12, range=(0.0, 1.0), density=True)
    features.extend(histogram.tolist())
    return np.asarray(features, dtype="float32")


def image_quality(image: Image.Image) -> dict:
    """Blur / brightness check so farmers get feedback on unusable photos.

    Uses OpenCV when it is installed and falls back to a NumPy Laplacian.
    """
    gray = np.asarray(image.convert("L"), dtype="float32")
    try:
        import cv2  # optional dependency

        sharpness = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    except ImportError:
        laplacian = (
            -4 * gray[1:-1, 1:-1]
            + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:]
        )
        sharpness = float(laplacian.var())
    brightness = float(gray.mean())
    warnings: list[str] = []
    if sharpness < 40:
        warnings.append("Image looks blurred - retake the photo holding the camera steady.")
    if brightness < 45:
        warnings.append("Image is very dark - take the photo in daylight.")
    elif brightness > 225:
        warnings.append("Image is over-exposed - avoid direct sunlight on the lens.")
    return {"sharpness": round(sharpness, 2), "brightness": round(brightness, 2), "warnings": warnings}


def _labels() -> list[str]:
    if LABELS_PATH.exists():
        return json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    return CLASS_NAMES


class DiseaseDetector:
    """Predicts a leaf disease class, preferring the CNN over the demo model."""

    def __init__(self) -> None:
        self._cnn = None
        self._demo = None

    @property
    def mode(self) -> str:
        if CNN_PATH.exists():
            return "cnn"
        if DEMO_PATH.exists():
            return "demo"
        return "untrained"

    def status(self) -> dict:
        metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}
        return {
            "mode": self.mode,
            "classes": _labels(),
            "metrics": metrics,
            "demo_mode": self.mode != "cnn",
            "disclaimer": DISCLAIMER,
        }

    def _load_cnn(self):
        if self._cnn is None:
            from tensorflow import keras  # imported lazily: TensorFlow is optional

            self._cnn = keras.models.load_model(CNN_PATH)
        return self._cnn

    def _load_demo(self):
        if self._demo is None:
            if not DEMO_PATH.exists():
                raise FileNotFoundError(
                    "No disease model available. Run `python -m ml.train_disease`."
                )
            self._demo = joblib.load(DEMO_PATH)
        return self._demo

    def predict(self, source) -> dict:
        image = load_image(source)
        mode = self.mode
        if mode == "cnn":
            model = self._load_cnn()
            probabilities = model.predict(np.expand_dims(preprocess(image), 0), verbose=0)[0]
            classes = _labels()
        else:
            bundle = self._load_demo()
            model = bundle["model"]
            probabilities = model.predict_proba(np.expand_dims(color_features(image), 0))[0]
            classes = list(model.classes_)

        order = np.argsort(probabilities)[::-1]
        label = classes[order[0]]
        info = DISEASE_INFO.get(label, {})
        return {
            "predicted_class": label,
            "disease": info.get("display_name", label.replace("_", " ").title()),
            "crop": info.get("crop", "Unknown"),
            "confidence": round(float(probabilities[order[0]]) * 100, 2),
            "severity": info.get("severity", "Unknown"),
            "prevention": info.get("prevention", []),
            "treatment": info.get("treatment", []),
            "alternatives": [
                {
                    "disease": DISEASE_INFO.get(classes[i], {}).get(
                        "display_name", classes[i].replace("_", " ").title()
                    ),
                    "confidence": round(float(probabilities[i]) * 100, 2),
                }
                for i in order[1:3]
            ],
            "image_quality": image_quality(image),
            "model_mode": mode,
            "demo_mode": mode != "cnn",
            "disclaimer": DISCLAIMER,
        }


detector = DiseaseDetector()
