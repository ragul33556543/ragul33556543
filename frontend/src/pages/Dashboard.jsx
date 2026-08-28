import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Loader from '../components/Loader'
import api from '../services/api'

const MODULE_CARDS = [
  { to: '/crop-recommendation', icon: '🌱', title: 'Crop Recommendation', text: 'Best crop from your soil test and weather.' },
  { to: '/disease-detection', icon: '🍃', title: 'Disease Detection', text: 'Upload a leaf photo to check for disease.' },
  { to: '/irrigation', icon: '💧', title: 'Irrigation', text: 'Method, duration and frequency for your field.' },
]

const TYPE_ICON = { crop: '🌱', disease: '🍃', irrigation: '💧' }

export default function Dashboard() {
  const [weather, setWeather] = useState(null)
  const [activity, setActivity] = useState([])
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.weather(), api.recentActivity(), api.health()])
      .then(([weatherData, activityData, healthData]) => {
        setWeather(weatherData)
        setActivity(activityData)
        setHealth(healthData)
      })
      .catch(() => setError('Could not reach the backend. Start it with: python -m backend.app'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <Loader label="Loading your dashboard…" />

  return (
    <>
      <h1>Farmer Dashboard</h1>
      <p className="muted">A quick view of today’s field conditions and your recent recommendations.</p>
      {error && <Alert type="error">{error}</Alert>}

      <div className="grid">
        {MODULE_CARDS.map((module) => (
          <Link key={module.to} to={module.to} className="card module-card">
            <div className="card-title">
              <span className="card-icon" aria-hidden="true">{module.icon}</span>
              <h2>{module.title}</h2>
            </div>
            <p className="muted">{module.text}</p>
          </Link>
        ))}
      </div>

      <div className="grid-2" style={{ marginTop: '1.25rem' }}>
        <Card icon="⛅" title="Weather" subtitle={weather ? weather.location : 'Sample data'}>
          {weather ? (
            <>
              <div className="stat-grid">
                <div className="stat"><div className="label">Temperature</div><div className="value">{weather.temperature} °C</div></div>
                <div className="stat"><div className="label">Humidity</div><div className="value">{weather.humidity} %</div></div>
                <div className="stat"><div className="label">Rainfall</div><div className="value">{weather.rainfall} mm</div></div>
                <div className="stat"><div className="label">Rain chance</div><div className="value">{weather.rain_probability} %</div></div>
              </div>
              <Alert type="info">{weather.advisory}</Alert>
              <Link to="/weather">See full weather →</Link>
            </>
          ) : (
            <p className="muted">Weather data unavailable.</p>
          )}
        </Card>

        <Card icon="🕘" title="Recent predictions">
          {activity.length === 0 ? (
            <p className="muted">Nothing yet. Try a crop recommendation to get started.</p>
          ) : (
            <ul className="tip-list">
              {activity.map((item) => (
                <li key={`${item.type}-${item.created_at}-${item.summary}`}>
                  <span aria-hidden="true">{TYPE_ICON[item.type]}</span>{' '}
                  {item.summary}{' '}
                  <span className="muted">· {new Date(item.created_at).toLocaleString()}</span>
                </li>
              ))}
            </ul>
          )}
          <Link to="/history">View full history →</Link>
        </Card>
      </div>

      {health && (
        <Card icon="⚙️" title="System status">
          <div className="stat-grid">
            <div className="stat">
              <div className="label">Crop model</div>
              <div className="value">{health.crop_model_trained ? 'Trained' : 'Not trained'}</div>
            </div>
            <div className="stat">
              <div className="label">Disease model</div>
              <div className="value">{health.disease_model_mode === 'cnn' ? 'CNN' : 'Demo classifier'}</div>
            </div>
            <div className="stat">
              <div className="label">API</div>
              <div className="value">{health.status}</div>
            </div>
          </div>
          {health.disease_model_mode !== 'cnn' && (
            <Alert type="warning">
              Disease detection is running the labelled demo model trained on synthetic images. Results are
              for demonstration only.
            </Alert>
          )}
        </Card>
      )}
    </>
  )
}
