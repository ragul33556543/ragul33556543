"""Generate the sample datasets used by the Smart Farming Assistant.

All data produced here is SYNTHETIC demonstration data built from published
agronomic ranges.  It is intended for prototype/academic use only and must not
be treated as validated agricultural measurements.
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATASET_DIR = ROOT / "dataset"

DISEASE_CLASSES = [
    "healthy",
    "tomato_early_blight",
    "tomato_late_blight",
    "tomato_leaf_mold",
    "potato_early_blight",
    "potato_late_blight",
    "pepper_bacterial_spot",
]

# crop -> (N, P, K, temperature, humidity, ph, rainfall) mean ranges
CROP_PROFILES = {
    "rice": ((70, 100), (35, 55), (35, 50), (24, 32), (75, 88), (5.5, 6.8), (170, 260)),
    "wheat": ((45, 75), (30, 50), (25, 40), (14, 22), (50, 65), (6.0, 7.5), (60, 110)),
    "maize": ((60, 95), (35, 60), (20, 40), (20, 30), (55, 72), (5.8, 7.0), (70, 130)),
    "cotton": ((90, 125), (35, 55), (30, 50), (24, 34), (55, 70), (6.0, 7.8), (60, 110)),
    "sugarcane": ((100, 140), (30, 50), (40, 60), (26, 36), (65, 80), (6.5, 7.8), (110, 170)),
    "groundnut": ((15, 35), (30, 50), (30, 50), (24, 32), (50, 70), (6.0, 7.0), (50, 95)),
    "tomato": ((50, 80), (45, 70), (45, 70), (18, 28), (60, 78), (6.0, 7.0), (60, 110)),
    "potato": ((60, 90), (40, 65), (60, 90), (14, 22), (65, 82), (5.0, 6.5), (70, 120)),
    "onion": ((45, 70), (35, 55), (35, 55), (16, 26), (55, 72), (6.0, 7.2), (55, 95)),
    "banana": ((85, 115), (55, 80), (85, 120), (24, 32), (72, 88), (5.8, 7.0), (150, 240)),
    "coconut": ((35, 60), (25, 45), (55, 85), (25, 33), (75, 90), (5.5, 7.0), (170, 270)),
    "chilli": ((55, 85), (40, 65), (35, 60), (20, 30), (55, 75), (6.0, 7.0), (60, 105)),
    "brinjal": ((60, 90), (40, 65), (40, 65), (20, 30), (60, 78), (5.8, 6.8), (65, 115)),
}

SEASONS = ["kharif", "rabi", "summer", "perennial"]

LOCATIONS = [
    "Coimbatore", "Madurai", "Thanjavur", "Erode", "Salem",
    "Tiruchirappalli", "Vellore", "Nagercoil", "Dindigul", "Villupuram",
]

WEATHER_CONDITIONS = ["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Heavy Rain", "Humid"]

SOIL_TYPES = ["sandy", "loamy", "clay", "silty"]
CROP_STAGES = ["germination", "vegetative", "flowering", "fruiting", "maturity"]
IRRIGATION_METHODS = ["Drip Irrigation", "Sprinkler Irrigation", "Surface/Flood Irrigation", "Furrow Irrigation"]


def _uniform(bounds: tuple[float, float]) -> float:
    return random.uniform(*bounds)


def generate_crop_csv(path: Path, rows_per_crop: int = 120) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "crop"])
        for crop, profile in CROP_PROFILES.items():
            n_r, p_r, k_r, t_r, h_r, ph_r, rain_r = profile
            for _ in range(rows_per_crop):
                writer.writerow([
                    round(_uniform(n_r)),
                    round(_uniform(p_r)),
                    round(_uniform(k_r)),
                    round(_uniform(t_r), 1),
                    round(_uniform(h_r), 1),
                    round(_uniform(ph_r), 2),
                    round(_uniform(rain_r), 1),
                    crop,
                ])


def generate_weather_csv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "location", "temperature", "humidity", "rainfall",
            "wind_speed", "weather_condition", "rain_probability",
        ])
        for location in LOCATIONS:
            condition = random.choice(WEATHER_CONDITIONS)
            rain_probability = {
                "Sunny": random.randint(0, 15),
                "Partly Cloudy": random.randint(10, 35),
                "Cloudy": random.randint(25, 55),
                "Light Rain": random.randint(55, 75),
                "Heavy Rain": random.randint(80, 98),
                "Humid": random.randint(30, 60),
            }[condition]
            rainfall = round(rain_probability * random.uniform(0.4, 1.6), 1)
            writer.writerow([
                location,
                round(random.uniform(20, 37), 1),
                round(random.uniform(45, 92), 1),
                rainfall,
                round(random.uniform(2, 22), 1),
                condition,
                rain_probability,
            ])


def _rule_based_method(soil_type: str, crop: str, moisture: float, rainfall: float, temperature: float) -> str:
    """Sample agronomic heuristic used only to label the demo irrigation dataset."""
    if crop in {"rice", "sugarcane"} and soil_type in {"clay", "silty"}:
        return "Surface/Flood Irrigation"
    if soil_type == "sandy":
        return "Drip Irrigation"
    if crop in {"tomato", "chilli", "brinjal", "banana", "onion", "coconut"}:
        return "Drip Irrigation"
    if crop in {"maize", "cotton", "groundnut", "potato"}:
        return "Furrow Irrigation" if soil_type in {"loamy", "clay"} else "Sprinkler Irrigation"
    if temperature > 33 and rainfall < 20:
        return "Sprinkler Irrigation"
    return "Sprinkler Irrigation" if moisture < 30 else "Furrow Irrigation"


def generate_irrigation_csv(path: Path, rows: int = 600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    crops = list(CROP_PROFILES)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "crop", "soil_type", "soil_moisture", "temperature",
            "humidity", "rainfall", "crop_stage", "irrigation_method",
        ])
        for _ in range(rows):
            crop = random.choice(crops)
            soil_type = random.choice(SOIL_TYPES)
            moisture = round(random.uniform(8, 75), 1)
            temperature = round(random.uniform(18, 40), 1)
            humidity = round(random.uniform(35, 92), 1)
            rainfall = round(random.uniform(0, 120), 1)
            stage = random.choice(CROP_STAGES)
            writer.writerow([
                crop, soil_type, moisture, temperature, humidity, rainfall, stage,
                _rule_based_method(soil_type, crop, moisture, rainfall, temperature),
            ])


def _demo_leaf_image(disease_class: str, index: int, size: int = 128):
    """Render a synthetic, clearly artificial leaf-like image.

    These are NOT real photographs of diseased plants.  They exist so the CNN
    training pipeline and the upload flow can be executed end to end offline.
    """
    from PIL import Image, ImageDraw

    rng = random.Random(f"{disease_class}-{index}")
    palette = {
        "healthy": ((36, 122, 48), (86, 176, 76), None),
        "tomato_early_blight": ((58, 110, 42), (108, 150, 60), (110, 78, 30)),
        "tomato_late_blight": ((44, 92, 46), (92, 132, 74), (54, 46, 40)),
        "tomato_leaf_mold": ((62, 124, 52), (128, 160, 70), (168, 158, 88)),
        "potato_early_blight": ((60, 104, 44), (118, 146, 62), (124, 92, 36)),
        "potato_late_blight": ((40, 86, 44), (86, 124, 68), (48, 52, 58)),
        "pepper_bacterial_spot": ((50, 116, 54), (100, 158, 74), (86, 66, 56)),
    }
    base, light, spot = palette[disease_class]
    img = Image.new("RGB", (size, size), (245, 245, 240))
    draw = ImageDraw.Draw(img)
    draw.ellipse((6, 10, size - 6, size - 10), fill=base)
    for _ in range(24):
        x = rng.randint(10, size - 20)
        y = rng.randint(14, size - 24)
        r = rng.randint(3, 9)
        draw.ellipse((x, y, x + r, y + r), fill=light)
    draw.line((size // 2, 12, size // 2, size - 12), fill=light, width=2)
    if spot is not None:
        for _ in range(rng.randint(6, 16)):
            x = rng.randint(14, size - 22)
            y = rng.randint(18, size - 26)
            r = rng.randint(4, 12)
            draw.ellipse((x, y, x + r, y + r), fill=spot)
    return img


def generate_demo_dataset(root: Path, train_per_class: int = 24, val_per_class: int = 8) -> None:
    for split, count in (("train", train_per_class), ("validation", val_per_class)):
        for disease_class in DISEASE_CLASSES:
            out_dir = root / split / disease_class
            out_dir.mkdir(parents=True, exist_ok=True)
            for i in range(count):
                _demo_leaf_image(disease_class, i if split == "train" else i + 1000).save(
                    out_dir / f"{disease_class}_{split}_{i:03d}.png"
                )
    (root / "README.md").write_text(
        "# Demo leaf-image dataset\n\n"
        "These images are SYNTHETIC placeholders generated by "
        "`ml/generate_sample_data.py`. They are not real photographs of diseased\n"
        "plants and carry no diagnostic value. Replace the folders with a real\n"
        "dataset (e.g. PlantVillage) before drawing any agronomic conclusion.\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate sample datasets")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--skip-images", action="store_true", help="Only generate the CSV datasets")
    args = parser.parse_args()

    random.seed(args.seed)
    generate_crop_csv(DATA_DIR / "crop_recommendation.csv")
    generate_weather_csv(DATA_DIR / "weather_data.csv")
    generate_irrigation_csv(DATA_DIR / "irrigation_data.csv")
    print(f"CSV datasets written to {DATA_DIR}")
    if not args.skip_images:
        generate_demo_dataset(DATASET_DIR)
        print(f"Demo leaf images written to {DATASET_DIR}")


if __name__ == "__main__":  # pragma: no cover
    main()
