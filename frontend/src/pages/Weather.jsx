import { useEffect, useState } from 'react'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Field from '../components/Field'
import Loader from '../components/Loader'
import api from '../services/api'

export default function Weather() {
  const [locations, setLocations] = useState([])
  const [location, setLocation] = useState('')
  const [weather, setWeather] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.weatherLocations().then(setLocations).catch(() => setLocations([]))
  }, [])

  useEffect(() => {
    setLoading(true)
    api.weather(location)
      .then((data) => { setWeather(data); setError('') })
      .catch((requestError) => setError(requestError.message))
      .finally(() => setLoading(false))
  }, [location])

  return (
    <>
      <h1>Weather</h1>
      <p className="muted">Sample field weather used by the crop and irrigation recommendations.</p>

      <Card icon="⛅" title="Field weather">
        <div className="form-grid">
          <Field label="Location" htmlFor="location">
            <select id="location" value={location} onChange={(event) => setLocation(event.target.value)}>
              {locations.map((name) => <option key={name} value={name}>{name}</option>)}
            </select>
          </Field>
        </div>

        {loading && <Loader label="Loading weather…" />}
        {error && !loading && <Alert type="error">{error}</Alert>}

        {weather && !loading && (
          <>
            <div className="stat-grid">
              <div className="stat"><div className="label">Temperature</div><div className="value">{weather.temperature} °C</div></div>
              <div className="stat"><div className="label">Humidity</div><div className="value">{weather.humidity} %</div></div>
              <div className="stat"><div className="label">Rainfall</div><div className="value">{weather.rainfall} mm</div></div>
              <div className="stat"><div className="label">Wind speed</div><div className="value">{weather.wind_speed} km/h</div></div>
              <div className="stat"><div className="label">Condition</div><div className="value">{weather.weather_condition}</div></div>
              <div className="stat"><div className="label">Rain probability</div><div className="value">{weather.rain_probability} %</div></div>
            </div>
            <Alert type="info">{weather.advisory}</Alert>
            <p className="disclaimer">Source: {weather.source}. Replace with a live weather API for production use.</p>
          </>
        )}
      </Card>
    </>
  )
}
