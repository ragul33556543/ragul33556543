import { useEffect, useState } from 'react'
import Alert from '../components/Alert'
import Card from '../components/Card'
import Loader from '../components/Loader'
import api from '../services/api'

const formatDate = (value) => new Date(value).toLocaleString()

function Table({ columns, rows, empty }) {
  if (!rows.length) return <p className="muted">{empty}</p>
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>{columns.map((column) => <th key={column.key}>{column.label}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              {columns.map((column) => <td key={column.key}>{column.render ? column.render(row) : row[column.key]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function History() {
  const [history, setHistory] = useState({ crop: [], disease: [], irrigation: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.history(100)
      .then(setHistory)
      .catch((requestError) => setError(requestError.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <Loader label="Loading saved predictions…" />

  return (
    <>
      <h1>Prediction History</h1>
      <p className="muted">Every recommendation is stored locally so you can compare results over time.</p>
      {error && <Alert type="error">{error}</Alert>}

      <Card icon="🌱" title="Crop recommendations">
        <Table
          empty="No crop recommendations yet."
          rows={history.crop}
          columns={[
            { key: 'created_at', label: 'Date', render: (row) => formatDate(row.created_at) },
            { key: 'soil', label: 'Soil (N-P-K / pH)', render: (row) => `${row.nitrogen}-${row.phosphorus}-${row.potassium} / ${row.ph}` },
            { key: 'weather', label: 'Weather (T / H / R)', render: (row) => `${row.temperature}°C / ${row.humidity}% / ${row.rainfall} mm` },
            { key: 'recommended_crop', label: 'Recommended crop' },
            { key: 'confidence', label: 'Confidence', render: (row) => `${row.confidence}%` },
          ]}
        />
      </Card>

      <Card icon="🍃" title="Disease detections">
        <Table
          empty="No disease checks yet."
          rows={history.disease}
          columns={[
            { key: 'created_at', label: 'Date', render: (row) => formatDate(row.created_at) },
            { key: 'image_name', label: 'Image' },
            { key: 'crop', label: 'Crop' },
            { key: 'disease', label: 'Disease' },
            { key: 'confidence', label: 'Confidence', render: (row) => `${row.confidence}%` },
          ]}
        />
      </Card>

      <Card icon="💧" title="Irrigation advice">
        <Table
          empty="No irrigation advice yet."
          rows={history.irrigation}
          columns={[
            { key: 'created_at', label: 'Date', render: (row) => formatDate(row.created_at) },
            { key: 'crop', label: 'Crop' },
            { key: 'soil_moisture', label: 'Soil moisture', render: (row) => `${row.soil_moisture}%` },
            { key: 'recommended_method', label: 'Method' },
            { key: 'irrigation_required', label: 'Status', render: (row) => (row.irrigation_required ? 'Irrigate now' : 'Not needed') },
          ]}
        />
      </Card>
    </>
  )
}
