import { useEffect, useRef, useState } from 'react'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Confidence from '../components/Confidence'
import Loader from '../components/Loader'
import api from '../services/api'

const ALLOWED = ['image/png', 'image/jpeg', 'image/bmp', 'image/webp']
const MAX_BYTES = 8 * 1024 * 1024

const SEVERITY_BADGE = { None: 'badge', Moderate: 'badge badge-warning', High: 'badge badge-danger' }

export default function DiseaseDetection() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [modelInfo, setModelInfo] = useState(null)
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef(null)

  useEffect(() => {
    api.diseaseModelInfo().then(setModelInfo).catch(() => setModelInfo(null))
  }, [])

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview) }, [preview])

  const selectFile = (selected) => {
    setResult(null)
    if (!selected) return
    if (!ALLOWED.includes(selected.type)) {
      setError('Please choose a PNG, JPG, BMP or WEBP image.')
      return
    }
    if (selected.size > MAX_BYTES) {
      setError('Image is larger than 8 MB. Please choose a smaller photo.')
      return
    }
    setError('')
    setFile(selected)
    setPreview(URL.createObjectURL(selected))
  }

  const submit = async (event) => {
    event.preventDefault()
    if (!file) {
      setError('Select a leaf image first.')
      return
    }
    setLoading(true)
    setError('')
    try {
      setResult(await api.detectDisease(file))
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <h1>Crop Disease Detection</h1>
      <p className="muted">Upload a clear photo of a single leaf. Daylight photos on a plain background work best.</p>

      {modelInfo?.demo_mode && (
        <Alert type="warning" title="Demo model active. ">
          The bundled classifier is trained on synthetic sample images so the app runs offline. Train the CNN
          with a real dataset (<code>python -m ml.train_disease</code>) before using it on your field photos.
        </Alert>
      )}

      <Card icon="🍃" title="Upload leaf image">
        <form onSubmit={submit}>
          <div
            className={`upload-zone ${dragging ? 'dragging' : ''}`}
            onClick={() => inputRef.current?.click()}
            onDragOver={(event) => { event.preventDefault(); setDragging(true) }}
            onDragLeave={() => setDragging(false)}
            onDrop={(event) => {
              event.preventDefault()
              setDragging(false)
              selectFile(event.dataTransfer.files?.[0])
            }}
            role="button"
            tabIndex={0}
            onKeyDown={(event) => { if (event.key === 'Enter') inputRef.current?.click() }}
          >
            <p style={{ margin: 0, fontWeight: 600 }}>📷 Tap to choose a photo or drag one here</p>
            <p className="muted" style={{ margin: '0.35rem 0 0' }}>PNG, JPG, BMP or WEBP · up to 8 MB</p>
            <input
              ref={inputRef}
              type="file"
              accept="image/*"
              capture="environment"
              hidden
              onChange={(event) => selectFile(event.target.files?.[0])}
            />
          </div>

          {preview && <img className="preview" src={preview} alt="Selected leaf preview" />}

          <div className="btn-row">
            <button className="btn" type="submit" disabled={loading || !file}>
              {loading ? 'Checking…' : 'Detect Disease'}
            </button>
            <button
              className="btn btn-secondary"
              type="button"
              onClick={() => { setFile(null); setPreview(''); setResult(null); setError('') }}
            >
              Clear
            </button>
          </div>
        </form>

        {loading && <Loader label="Analysing the leaf image…" />}
        {error && !loading && <Alert type="error">{error}</Alert>}
      </Card>

      {result && (
        <Card icon="🔍" title="Detection result">
          <p className="result-headline">{result.disease}</p>
          <Confidence value={result.confidence} />

          <div className="stat-grid">
            <div className="stat">
              <div className="label">Crop</div>
              <div className="value">{result.crop}</div>
            </div>
            <div className="stat">
              <div className="label">Severity</div>
              <div className="value">
                <span className={SEVERITY_BADGE[result.severity] || 'badge badge-info'}>{result.severity}</span>
              </div>
            </div>
            <div className="stat">
              <div className="label">Model</div>
              <div className="value">{result.model_mode === 'cnn' ? 'CNN' : 'Demo classifier'}</div>
            </div>
            <div className="stat">
              <div className="label">Image</div>
              <div className="value" style={{ fontSize: '0.95rem' }}>{result.image_name}</div>
            </div>
          </div>

          {result.image_quality?.warnings?.length > 0 && (
            <Alert type="warning" title="Image quality">
              <ul className="tip-list">
                {result.image_quality.warnings.map((warning) => <li key={warning}>{warning}</li>)}
              </ul>
            </Alert>
          )}

          <h3>Preventive steps</h3>
          <ul className="tip-list">
            {result.prevention.map((item) => <li key={item}>{item}</li>)}
          </ul>

          <h3>Treatment / care</h3>
          <ul className="tip-list">
            {result.treatment.map((item) => <li key={item}>{item}</li>)}
          </ul>

          {result.alternatives?.length > 0 && (
            <>
              <h3>Other possibilities</h3>
              <ul className="tip-list">
                {result.alternatives.map((item) => <li key={item.disease}>{item.disease} — {item.confidence}%</li>)}
              </ul>
            </>
          )}

          <p className="disclaimer">{result.disclaimer}</p>
        </Card>
      )}
    </>
  )
}
