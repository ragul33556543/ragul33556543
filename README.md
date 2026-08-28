# AI-Based Smart Farming Assistant for Crop Recommendation, Disease Detection and Smart Irrigation

An academic final-year project: a decision-support web application that helps farmers pick a suitable
crop, check a leaf photo for common diseases, and plan irrigation — all in one farmer-friendly
dashboard.

> **Prototype notice.** The bundled datasets are synthetic samples generated for demonstration. Every
> output is decision support only and must be verified with a qualified agricultural expert.

## Modules

| Module | Input | Output |
| ------ | ----- | ------ |
| Crop Recommendation | N, P, K, pH, soil moisture, temperature, humidity, rainfall, season, location | Recommended crop, confidence, soil/weather suitability, season, cultivation notes, irrigation level, fertiliser category, explanation |
| Disease Detection | Leaf image upload with preview | Disease, confidence, crop, severity, prevention and treatment guidance, image-quality feedback |
| Smart Irrigation | Crop, soil type, soil moisture, temperature, humidity, rainfall forecast, growth stage, field size, current method | Method, irrigation required yes/no, duration, frequency, reasons, water-saving tips |
| Weather | Location | Temperature, humidity, rainfall, wind speed, condition, rain probability, advisory |
| Dashboard | — | Module cards, weather, recent predictions, model status |
| History | — | Tables of past crop, disease and irrigation predictions |

Project flow:

```
Soil test + weather            → ML classifier      → Crop recommendation
Leaf image                     → CNN / demo model   → Disease detection
Soil moisture + crop + soil + weather → rule engine → Irrigation plan
All modules                    → Dashboard + History (SQLite)
```

## Technology stack

* **Frontend:** React 18, Vite, React Router, responsive CSS (green agriculture theme)
* **Backend:** Python, Flask, REST APIs, JSON responses
* **Machine learning:** Pandas, NumPy, scikit-learn (Random Forest / Decision Tree / KNN / SVM),
  TensorFlow-Keras CNN (optional), OpenCV (optional image-quality check)
* **Database:** SQLite (`database/schema.sql`)

## Project structure

```
frontend/            React + Vite app
  src/components/    Navbar, Card, Field, Alert, Loader, Confidence
  src/pages/         Home, Dashboard, CropRecommendation, DiseaseDetection, Irrigation, Weather, History, About
  src/services/      api.js (REST client)
  src/styles/        global.css
backend/
  app.py             Flask application factory + error handlers
  routes/            crop, disease, irrigation, weather, history blueprints
  services/          validation, weather service
  models/db.py       SQLite history storage
  requirements.txt
ml/
  crop_model.py      Model selection, training, inference, agronomic notes
  disease_model.py   CNN / demo classifier, preprocessing, image-quality check
  irrigation_model.py Rule-based irrigation engine
  train_crop.py      Trains and selects the best crop model
  train_disease.py   CNN pipeline (falls back to the demo classifier)
  generate_sample_data.py  Creates every sample dataset
data/                crop_recommendation.csv, weather_data.csv, irrigation_data.csv
dataset/             train/ and validation/ leaf-image folders (7 classes)
database/schema.sql  SQLite schema
docs/API.md          Full API documentation
tests/test_api.py    API smoke tests
```

## Installation

Requirements: Python 3.10+, Node.js 18+.

```bash
git clone https://github.com/ragul33556543/ragul33556543.git
cd ragul33556543

# 1. Backend + ML environment
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt

# 2. Sample datasets (CSVs + demo leaf images)
python ml/generate_sample_data.py

# 3. Train the models
python -m ml.train_crop              # selects the best of RF / DT / KNN / SVM
python -m ml.train_disease --demo    # demo classifier (no TensorFlow needed)

# 4. Frontend
cd frontend && npm install && cd ..
```

### Optional: train the real CNN

```bash
pip install tensorflow==2.17.0
python -m ml.train_disease --epochs 20
```

The API automatically serves the CNN once `ml/artifacts/disease_cnn.keras` exists; until then it
serves the demo classifier and every response is marked `"demo_mode": true`. The bundled leaf images
are synthetic placeholders — replace `dataset/train` and `dataset/validation` with a real dataset
(e.g. PlantVillage) before quoting any accuracy figure.

## Run the application

Two terminals:

```bash
# Terminal 1 - backend on http://localhost:5000
source .venv/bin/activate
python -m backend.app

# Terminal 2 - frontend on http://localhost:5173
cd frontend
npm run dev
```

Open <http://localhost:5173>. The Vite dev server proxies `/api` to the Flask backend, so no extra
configuration is needed. For a production build: `cd frontend && npm run build && npm run preview`.

## Sample test inputs

**Crop recommendation**

| N | P | K | pH | Temperature | Humidity | Rainfall | Expected |
| - | - | - | -- | ----------- | -------- | -------- | -------- |
| 80 | 40 | 40 | 6.5 | 28 °C | 75 % | 180 mm | Rice |
| 60 | 45 | 30 | 6.8 | 18 °C | 58 % | 85 mm | Wheat |
| 70 | 55 | 75 | 5.8 | 17 °C | 75 % | 95 mm | Potato |

**Irrigation**

| Crop | Soil | Moisture | Temperature | Rain forecast | Expected |
| ---- | ---- | -------- | ----------- | ------------- | -------- |
| tomato | sandy | 25 % | 32 °C | 2 mm | Drip irrigation, irrigate now |
| rice | clay | 55 % | 28 °C | 60 mm | Delay irrigation - rain expected |

**Disease detection** — upload any file from
`dataset/validation/<class>/`, for example
`dataset/validation/tomato_early_blight/tomato_early_blight_validation_000.png`.

Quick API check:

```bash
curl -X POST http://localhost:5000/api/crop/recommend \
  -H 'Content-Type: application/json' \
  -d '{"N":80,"P":40,"K":40,"ph":6.5,"temperature":28,"humidity":75,"rainfall":180}'
```

## API

See [docs/API.md](docs/API.md) for every endpoint, payload and error code.

| Method | Endpoint |
| ------ | -------- |
| POST | `/api/crop/recommend` |
| POST | `/api/disease/predict` |
| POST | `/api/irrigation/recommend` |
| GET  | `/api/weather` |
| GET  | `/api/history` |
| GET  | `/api/crops` |

## Tests and linting

```bash
source .venv/bin/activate
pytest tests -q
ruff check backend ml

cd frontend && npm run lint && npm run build
```

## Notes and limitations

* Datasets are synthetic; accuracy figures describe the sample data only, not field performance.
* Weather comes from `data/weather_data.csv`; swap `backend/services/weather_service.py` for a live
  provider to use real forecasts.
* Disease predictions in demo mode are illustrative and carry no diagnostic value.
* Irrigation advice is rule-based decision support built on sample agronomic thresholds.
