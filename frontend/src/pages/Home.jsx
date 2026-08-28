import { Link } from 'react-router-dom'
import Card from '../components/Card'

const MODULES = [
  {
    to: '/crop-recommendation',
    icon: '🌱',
    title: 'Crop Recommendation',
    text: 'Enter your soil test values and weather. Get the best crop for your field with reasons.',
  },
  {
    to: '/disease-detection',
    icon: '🍃',
    title: 'Disease Detection',
    text: 'Upload a leaf photo to check for common tomato, potato and pepper diseases.',
  },
  {
    to: '/irrigation',
    icon: '💧',
    title: 'Smart Irrigation',
    text: 'Know when to water, which method suits your soil, and how long to run it.',
  },
  {
    to: '/weather',
    icon: '⛅',
    title: 'Weather',
    text: 'Field weather summary used by the crop and irrigation advice.',
  },
]

export default function Home() {
  return (
    <>
      <section className="hero">
        <h1>AI-Based Smart Farming Assistant</h1>
        <p>
          Crop recommendation, leaf disease detection and smart irrigation advice in one simple place.
          Enter your field details and get clear guidance in plain language.
        </p>
        <div className="btn-row">
          <Link className="btn" to="/dashboard">Open Dashboard</Link>
          <Link className="btn btn-secondary" to="/crop-recommendation">Recommend a Crop</Link>
        </div>
      </section>

      <div className="grid">
        {MODULES.map((module) => (
          <Link key={module.to} to={module.to} className="card module-card">
            <div className="card-title">
              <span className="card-icon" aria-hidden="true">{module.icon}</span>
              <h2>{module.title}</h2>
            </div>
            <p className="muted">{module.text}</p>
          </Link>
        ))}
      </div>

      <Card title="How it works" icon="🧭">
        <ol className="tip-list">
          <li>Soil test values + weather → machine learning model → recommended crop.</li>
          <li>Leaf photo → image classification model → disease, severity and care steps.</li>
          <li>Soil moisture + crop + soil type + weather → irrigation method and schedule.</li>
          <li>Every result is saved in History so you can compare later.</li>
        </ol>
      </Card>
    </>
  )
}
