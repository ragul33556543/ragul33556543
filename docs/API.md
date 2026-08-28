# API Documentation

Base URL (development): `http://localhost:5000/api`
All responses are JSON. Errors use `{"error": "...", "errors": {"field": "message"}}`.

| Method | Endpoint | Purpose |
| ------ | -------- | ------- |
| GET  | `/api/health` | Service status and model availability |
| POST | `/api/crop/recommend` | Crop recommendation from soil + weather |
| GET  | `/api/crop/list` / `/api/crops` | Supported crops with agronomic notes |
| GET  | `/api/crop/model-info` | Selected model and accuracy metrics |
| POST | `/api/disease/predict` | Leaf disease detection (multipart image) |
| GET  | `/api/disease/model-info` | CNN vs demo mode, classes, metrics |
| POST | `/api/irrigation/recommend` | Irrigation method and schedule |
| GET  | `/api/irrigation/options` | Crops, soil types, stages, methods |
| GET  | `/api/weather` | Sample weather for a location |
| GET  | `/api/weather/locations`, `/api/weather/all` | Location list / all records |
| GET  | `/api/history` | Stored predictions (`?limit=50`) |
| GET  | `/api/history/recent` | Ten most recent predictions |

---

## POST /api/crop/recommend

Request:

```json
{
  "N": 80, "P": 40, "K": 40, "ph": 6.5,
  "soil_moisture": 45, "temperature": 28, "humidity": 75, "rainfall": 180,
  "season": "Kharif", "location": "Thanjavur"
}
```

`N`, `P`, `K`, `ph`, `temperature`, `humidity`, `rainfall` are required.
`soil_moisture`, `season`, `location` are optional and stored with the history record.

Response (trimmed):

```json
{
  "recommended_crop": "rice",
  "confidence": 76.8,
  "model_used": "random_forest",
  "alternatives": [{"crop": "maize", "confidence": 7.6}],
  "soil_suitability": {"rating": "Highly suitable", "score": 100.0, "notes": ["..."]},
  "weather_suitability": {"rating": "Highly suitable", "score": 100.0, "notes": ["..."]},
  "expected_season": "Kharif (June-November)",
  "cultivation_info": "Puddled transplanting, 20x15 cm spacing ...",
  "irrigation_level": "High",
  "fertilizer_category": "Nitrogen rich (Urea + DAP)",
  "explanation": "Rice was recommended with 76.8% confidence because ...",
  "history_id": 1,
  "disclaimer": "Decision-support output from a prototype model ..."
}
```

## POST /api/disease/predict

`multipart/form-data` with an `image` field (PNG/JPG/BMP/WEBP, max 8 MB).

```bash
curl -F "image=@dataset/validation/tomato_early_blight/tomato_early_blight_validation_000.png" \
     http://localhost:5000/api/disease/predict
```

Response (trimmed):

```json
{
  "predicted_class": "tomato_early_blight",
  "disease": "Tomato Early Blight",
  "crop": "Tomato",
  "confidence": 98.67,
  "severity": "Moderate",
  "prevention": ["Remove heavily affected lower leaves.", "..."],
  "treatment": ["Mulch the beds to stop soil splash onto leaves.", "..."],
  "image_quality": {"sharpness": 2600.07, "brightness": 148.6, "warnings": []},
  "model_mode": "demo",
  "demo_mode": true,
  "disclaimer": "Prototype output. This system does not replace an agricultural expert ..."
}
```

`model_mode` is `cnn` once a Keras model exists at `ml/artifacts/disease_cnn.keras`, otherwise
`demo` for the clearly labelled sample classifier.

## POST /api/irrigation/recommend

```json
{
  "crop": "tomato", "soil_type": "sandy", "soil_moisture": 25,
  "temperature": 32, "humidity": 55, "rainfall_forecast": 2,
  "crop_stage": "flowering", "field_size": 1,
  "current_method": "Surface/Flood Irrigation"
}
```

`crop`, `soil_type`, `soil_moisture`, `temperature` are required.
Soil types: `sandy`, `loamy`, `clay`, `silty`.
Stages: `germination`, `vegetative`, `flowering`, `fruiting`, `maturity`.

Response (trimmed):

```json
{
  "recommended_method": "Drip Irrigation",
  "irrigation_required": true,
  "status": "Irrigate now",
  "duration_minutes": 75,
  "frequency": "Every 1.5 day(s)",
  "moisture_threshold": 45.5,
  "moisture_deficit": 20.5,
  "reason": "Soil moisture 25% is below the 46% threshold ...",
  "water_saving_tips": ["Irrigate early morning or late evening ..."],
  "history_id": 1
}
```

## GET /api/weather

`GET /api/weather?location=Coimbatore`

```json
{
  "location": "Coimbatore", "temperature": 27.8, "humidity": 72.1,
  "rainfall": 57.6, "wind_speed": 10.7, "weather_condition": "Cloudy",
  "rain_probability": 42, "advisory": "Normal field conditions for routine operations.",
  "source": "sample dataset (data/weather_data.csv)"
}
```

Unknown locations return HTTP 404.

## GET /api/history

`GET /api/history?limit=50` returns `{"crop": [...], "disease": [...], "irrigation": [...]}`
sorted newest first, matching the tables in `database/schema.sql`.

## Error codes

| Status | Meaning |
| ------ | ------- |
| 400 | Validation failed (`errors` maps field → message) or unreadable image |
| 404 | Unknown endpoint or unknown weather location |
| 413 | Uploaded file larger than 8 MB |
| 503 | A model artifact is missing - run the training scripts |
