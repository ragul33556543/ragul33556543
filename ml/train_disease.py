"""Train the leaf disease classifier.

Run from the project root:

    python -m ml.train_disease            # CNN if TensorFlow is installed, else demo model
    python -m ml.train_disease --demo     # force the lightweight demo classifier

The CNN pipeline uses Conv2D / MaxPooling2D / Flatten / Dense / Dropout with
rescaling and data augmentation over dataset/train and dataset/validation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml.disease_model import (
    ARTIFACT_DIR,
    CNN_PATH,
    DATASET_DIR,
    DEMO_PATH,
    IMAGE_SIZE,
    LABELS_PATH,
    METRICS_PATH,
    color_features,
    load_image,
)

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp"}


def _iter_images(split_dir: Path):
    for class_dir in sorted(p for p in split_dir.iterdir() if p.is_dir()):
        for image_path in sorted(class_dir.iterdir()):
            if image_path.suffix.lower() in IMAGE_SUFFIXES:
                yield image_path, class_dir.name


def _load_split(split_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    features, labels = [], []
    for image_path, label in _iter_images(split_dir):
        features.append(color_features(load_image(image_path)))
        labels.append(label)
    if not features:
        raise FileNotFoundError(
            f"No images found in {split_dir}. Run `python ml/generate_sample_data.py`."
        )
    return np.vstack(features), np.asarray(labels)


def train_demo(dataset_dir: Path = DATASET_DIR) -> dict:
    x_train, y_train = _load_split(dataset_dir / "train")
    x_val, y_val = _load_split(dataset_dir / "validation")

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(n_estimators=300, random_state=42)),
    ])
    model.fit(x_train, y_train)
    predictions = model.predict(x_val)
    accuracy = float(accuracy_score(y_val, predictions))

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "feature": "color_histogram"}, DEMO_PATH)
    LABELS_PATH.write_text(json.dumps(sorted(set(y_train.tolist()))), encoding="utf-8")
    metrics = {
        "mode": "demo",
        "validation_accuracy": accuracy,
        "train_images": len(y_train),
        "validation_images": len(y_val),
        "note": (
            "Trained on synthetic demo images. Accuracy reflects the synthetic data only "
            "and says nothing about real-world diagnostic performance."
        ),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(classification_report(y_val, predictions, zero_division=0))
    return metrics


def train_cnn(dataset_dir: Path = DATASET_DIR, epochs: int = 15, batch_size: int = 16) -> dict:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers

    train_ds = keras.utils.image_dataset_from_directory(
        dataset_dir / "train", image_size=IMAGE_SIZE, batch_size=batch_size, label_mode="int", seed=42
    )
    val_ds = keras.utils.image_dataset_from_directory(
        dataset_dir / "validation", image_size=IMAGE_SIZE, batch_size=batch_size, label_mode="int", seed=42
    )
    class_names = train_ds.class_names
    train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds.prefetch(tf.data.AUTOTUNE)

    model = keras.Sequential([
        layers.Input(shape=(*IMAGE_SIZE, 3)),
        layers.Rescaling(1.0 / 255),
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.15),
        layers.RandomZoom(0.1),
        layers.Conv2D(32, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Conv2D(64, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Conv2D(128, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.4),
        layers.Dense(len(class_names), activation="softmax"),
    ])
    model.compile(
        optimizer="adam",
        loss=keras.losses.SparseCategoricalCrossentropy(),
        metrics=["accuracy"],
    )
    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs)

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    model.save(CNN_PATH)
    LABELS_PATH.write_text(json.dumps(class_names), encoding="utf-8")
    metrics = {
        "mode": "cnn",
        "validation_accuracy": float(history.history["val_accuracy"][-1]),
        "epochs": epochs,
        "classes": class_names,
        "note": (
            "Trained on the bundled leaf-image dataset. Replace dataset/ with a real "
            "dataset (e.g. PlantVillage) before quoting any accuracy figure."
        ),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Train leaf disease classifier")
    parser.add_argument("--dataset", type=Path, default=DATASET_DIR)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--demo", action="store_true", help="Force the lightweight demo classifier")
    args = parser.parse_args()

    if args.demo:
        metrics = train_demo(args.dataset)
    else:
        try:
            metrics = train_cnn(args.dataset, epochs=args.epochs)
        except ImportError:
            print("TensorFlow is not installed - falling back to the demo classifier.\n")
            metrics = train_demo(args.dataset)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
