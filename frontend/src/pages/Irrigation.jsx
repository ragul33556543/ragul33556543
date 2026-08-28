import { useEffect, useState } from 'react'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Field from '../components/Field'
import Loader from '../components/Loader'
import api from '../services/api'

const NUMERIC_FIELDS = [
  { name: 'soil_moisture', label: 'Soil moisture (%)', hint: '0-100', min: 0, max: 100, step: 0.1 },
  { name: 'temperature', label: 'Temperature (°C)', hint: '-10 to 60', min: -10, max: 60, step: 0.1 },
  { name: 'humidity', label: 'Humidity (%)', hint: 'Optional, 0-100', min: 0, max: 100, step: 0.1, optional: true },
  { name: 'rainfall_forecast', label: 'Rainfall forecast (mm)', hint: 'Optional, next 24-48 h', min: 0, max: 1000, step: 0.1, optional: true },
  { name: 'field_size', label: 'Field size (acres)', hint: 'Optional', min: 0.01, max: 1000, step: 0.1, optional: true },
]

const EMPTY = {
  crop: 'tomato', soil_type: 'sandy', crop_stage: 'flowering', current_method: '',
  soil_moisture: '', temperature: '', humidity: '', rainfall_forecast: '', field_size: '',
}

const SAMPLE = {
  crop: 'tomato', soil_type: 'sandy', crop_stage: 'flowering', current_method: 'Surface/Flood Irrigation',
  soil_moisture: '25', temperature: '32', humidity: '55', rainfall_forecast: '2', field_size: '1',
}

export default function Irrigation() {
  const [options, setOptions] = useState({ crops: [], soil_types: [], crop_stages: [], irrigation_methods: [] })
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  useEffect(() => {
    api.irrigationOptions().then(setOptions).catch(() => setError('Could not load form options. Is the backend running?'))
  }, [])

  const update = (name, value) => setForm((current) => ({ ...current, [name]: value }))

  const validate = () => {
    const found = {}
    NUMERIC_FIELDS.forEach((field) => {
      const raw = form[field.name]
      if (raw === '') {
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
    setError('')
    const found = validate()
    setErrors(found)
    if (Object.keys(found).length > 0) return

    setLoading(true)
    setResult(null)
    try {
      const payload = { ...form }
      Object.keys(payload).forEach((key) => { if (payload[key] === '') delete payload[key] })
      setResult(await api.recommendIrrigation(payload))
    } catch (requestError) {
      setErrors(requestError.fieldErrors || {})
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <h1>Smart Irrigation Recommendation</h1>
      <p className="muted">Tell us about your field and we will suggest the method, timing and duration.</p>

      <Card icon="💧" title="Field details">
        <form onSubmit={submit} noValidate>
          <div className="form-grid">
            <Field label="Crop" htmlFor="crop">
              <select id="crop" value={form.crop} onChange={(event) => update('crop', event.target.value)}>
                {options.crops.map((crop) => <option key={crop} value={crop}>{crop}</option>)}
              </select>
            </Field>
            <Field label="Soil type" htmlFor="soil_type">
              <select id="soil_type" value={form.soil_type} onChange={(event) => update('soil_type', event.target.value)}>
                {options.soil_types.map((soil) => <option key={soil} value={soil}>{soil}</option>)}
              </select>
            </Field>
            <Field label="Crop growth stage" htmlFor="crop_stage">
              <select id="crop_stage" value={form.crop_stage} onChange={(event) => update('crop_stage', event.target.value)}>
                {options.crop_stages.map((stage) => <option key={stage} value={stage}>{stage}</option>)}
              </select>
            </Field>
            {NUMERIC_FIELDS.map((field) => (
              <Field key={field.name} label={field.label} hint={field.hint} error={errors[field.name]} htmlFor={field.name}>
                <input
                  id={field.name}
                  type="number"
                  step={field.step}
                  value={form[field.name]}
                  onChange={(event) => update(field.name, event.target.value)}
                  placeholder={field.optional ? 'Optional' : ''}
                />
              </Field>
            ))}
            <Field label="Current irrigation method" hint="Optional" htmlFor="current_method">
              <select id="current_method" value={form.current_method} onChange={(event) => update('current_method', event.target.value)}>
                <option value="">Not sure</option>
                {options.irrigation_methods.map((method) => <option key={method} value={method}>{method}</option>)}
              </select>
            </Field>
          </div>

          <div className="btn-row">
            <button className="btn" type="submit" disabled={loading}>
              {loading ? 'Calculating…' : 'Get Irrigation Advice'}
            </button>
            <button className="btn btn-secondary" type="button" onClick={() => { setForm(SAMPLE); setErrors({}) }}>
              Fill sample values
            </button>
            <button className="btn btn-secondary" type="button" onClick={() => { setForm(EMPTY); setErrors({}); setResult(null) }}>
              Clear
            </button>
          </div>
        </form>

        {loading && <Loader label="Checking soil moisture and weather…" />}
        {error && !loading && <Alert type="error">{error}</Alert>}
      </Card>

      {result && (
        <Card icon="🚿" title="Irrigation advice">
          <p className="result-headline">{result.recommended_method}</p>
          <p>
            <span className={result.irrigation_required ? 'badge badge-warning' : 'badge'}>
              {result.irrigation_required ? 'Irrigation required: Yes' : 'Irrigation required: No'}
            </span>{' '}
            <span className="badge badge-info">{result.status}</span>
          </p>

          <div className="stat-grid">
            <div className="stat">
              <div className="label">Suggested duration</div>
              <div className="value">{result.duration_minutes > 0 ? `${result.duration_minutes} minutes` : '—'}</div>
            </div>
            <div className="stat">
              <div className="label">Frequency</div>
              <div className="value">{result.frequency}</div>
            </div>
            <div className="stat">
              <div className="label">Moisture threshold</div>
              <div className="value">{result.moisture_threshold}%</div>
            </div>
            <div className="stat">
              <div className="label">Moisture deficit</div>
              <div className="value">{result.moisture_deficit}%</div>
            </div>
            <div className="stat">
              <div className="label">Soil retention</div>
              <div className="value">{result.soil_profile.retention}</div>
            </div>
            <div className="stat">
              <div className="label">Next check</div>
              <div className="value">{result.next_check}</div>
            </div>
          </div>

          <h3 style={{ marginTop: '1.25rem' }}>Why this advice</h3>
          <ul className="tip-list">
            {result.reasons.map((reason) => <li key={reason}>{reason}</li>)}
          </ul>

          {result.method_change_note && <Alert type="info">{result.method_change_note}</Alert>}

          <h3>Water saving tips</h3>
          <ul className="tip-list">
            {result.water_saving_tips.map((tip) => <li key={tip}>{tip}</li>)}
          </ul>

          <p className="disclaimer">{result.disclaimer}</p>
        </Card>
      )}
    </>
  )
}
