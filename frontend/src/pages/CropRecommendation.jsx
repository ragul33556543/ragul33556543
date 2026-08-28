import { useState } from 'react'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Confidence from '../components/Confidence'
import Field from '../components/Field'
import Loader from '../components/Loader'
import api from '../services/api'

const NUMERIC_FIELDS = [
  { name: 'N', label: 'Nitrogen (N)', hint: 'kg/ha, 0-300', min: 0, max: 300 },
  { name: 'P', label: 'Phosphorus (P)', hint: 'kg/ha, 0-300', min: 0, max: 300 },
  { name: 'K', label: 'Potassium (K)', hint: 'kg/ha, 0-300', min: 0, max: 300 },
  { name: 'ph', label: 'Soil pH', hint: '0-14', min: 0, max: 14, step: 0.1 },
  { name: 'soil_moisture', label: 'Soil moisture (%)', hint: 'Optional, 0-100', min: 0, max: 100, optional: true },
  { name: 'temperature', label: 'Temperature (°C)', hint: '-10 to 60', min: -10, max: 60, step: 0.1 },
  { name: 'humidity', label: 'Humidity (%)', hint: '0-100', min: 0, max: 100, step: 0.1 },
  { name: 'rainfall', label: 'Rainfall (mm)', hint: '0-1000', min: 0, max: 1000, step: 0.1 },
]

const SEASONS = ['Kharif', 'Rabi', 'Summer', 'Perennial']

const SAMPLE = {
  N: '80', P: '40', K: '40', ph: '6.5', soil_moisture: '45',
  temperature: '28', humidity: '75', rainfall: '180',
  season: 'Kharif', location: 'Thanjavur',
}

const EMPTY = {
  N: '', P: '', K: '', ph: '', soil_moisture: '',
  temperature: '', humidity: '', rainfall: '', season: '', location: '',
}

export default function CropRecommendation() {
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  const update = (name, value) => setForm((current) => ({ ...current, [name]: value }))

  const validate = () => {
    const found = {}
    NUMERIC_FIELDS.forEach((field) => {
      const raw = form[field.name]
      if (raw === '' || raw === null) {
        if (!field.optional) found[field.name] = 'This field is required.'
        return
      }
      const value = Number(raw)
      if (Number.isNaN(value)) found[field.name] = 'Enter a valid number.'
      else if (value < field.min || value > field.max) found[field.name] = `Enter a value between ${field.min} and ${field.max}.`
    })
    return found
  }

  const submit = async (event) => {
    event.preventDefault()
    setMessage('')
    const found = validate()
    setErrors(found)
    if (Object.keys(found).length > 0) return

    setLoading(true)
    setResult(null)
    try {
      const payload = { ...form }
      if (payload.soil_moisture === '') delete payload.soil_moisture
      const data = await api.recommendCrop(payload)
      setResult(data)
      setMessage('Recommendation ready.')
    } catch (error) {
      setErrors(error.fieldErrors || {})
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <h1>Crop Recommendation</h1>
      <p className="muted">Enter your soil test report and current weather to see which crop fits your field best.</p>

      <Card icon="🌱" title="Soil and weather details">
        <form onSubmit={submit} noValidate>
          <div className="form-grid">
            {NUMERIC_FIELDS.map((field) => (
              <Field key={field.name} label={field.label} hint={field.hint} error={errors[field.name]} htmlFor={field.name}>
                <input
                  id={field.name}
                  name={field.name}
                  type="number"
                  step={field.step || 1}
                  value={form[field.name]}
                  onChange={(event) => update(field.name, event.target.value)}
                  placeholder={field.optional ? 'Optional' : ''}
                />
              </Field>
            ))}
            <Field label="Season" hint="Optional" htmlFor="season">
              <select id="season" value={form.season} onChange={(event) => update('season', event.target.value)}>
                <option value="">Select season</option>
                {SEASONS.map((season) => <option key={season} value={season}>{season}</option>)}
              </select>
            </Field>
            <Field label="Location" hint="Optional - village or district" htmlFor="location">
              <input id="location" value={form.location} onChange={(event) => update('location', event.target.value)} />
            </Field>
          </div>

          <div className="btn-row">
            <button className="btn" type="submit" disabled={loading}>
              {loading ? 'Analysing…' : 'Recommend Crop'}
            </button>
            <button className="btn btn-secondary" type="button" onClick={() => { setForm(SAMPLE); setErrors({}) }}>
              Fill sample values
            </button>
            <button className="btn btn-secondary" type="button" onClick={() => { setForm(EMPTY); setErrors({}); setResult(null); setMessage('') }}>
              Clear
            </button>
          </div>
        </form>

        {loading && <Loader label="Running the crop recommendation model…" />}
        {message && !loading && (
          <Alert type={result ? 'success' : 'error'}>{message}</Alert>
        )}
      </Card>

      {result && (
        <Card icon="✅" title="Recommended crop">
          <p className="result-headline">{result.recommended_crop.toUpperCase()}</p>
          <Confidence value={result.confidence} />
          <p style={{ marginTop: '0.75rem' }}>{result.explanation}</p>

          <div className="stat-grid">
            <div className="stat">
              <div className="label">Soil suitability</div>
              <div className="value">{result.soil_suitability.rating}</div>
            </div>
            <div className="stat">
              <div className="label">Weather suitability</div>
              <div className="value">{result.weather_suitability.rating}</div>
            </div>
            <div className="stat">
              <div className="label">Growing season</div>
              <div className="value">{result.expected_season}</div>
            </div>
            <div className="stat">
              <div className="label">Irrigation level</div>
              <div className="value">{result.irrigation_level}</div>
            </div>
            <div className="stat">
              <div className="label">Fertiliser category</div>
              <div className="value">{result.fertilizer_category}</div>
            </div>
            <div className="stat">
              <div className="label">Model used</div>
              <div className="value">{result.model_used}</div>
            </div>
          </div>

          <h3 style={{ marginTop: '1.25rem' }}>Cultivation notes</h3>
          <p className="muted">{result.cultivation_info}</p>

          <h3>Soil notes</h3>
          <ul className="tip-list">
            {result.soil_suitability.notes.map((note) => <li key={note}>{note}</li>)}
          </ul>

          <h3>Weather notes</h3>
          <ul className="tip-list">
            {result.weather_suitability.notes.map((note) => <li key={note}>{note}</li>)}
          </ul>

          <h3>Other options</h3>
          <ul className="tip-list">
            {result.alternatives.map((item) => (
              <li key={item.crop}>{item.crop} — {item.confidence}%</li>
            ))}
          </ul>

          <p className="disclaimer">{result.disclaimer}</p>
        </Card>
      )}
    </>
  )
}
