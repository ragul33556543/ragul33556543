import Card from '../components/Card'

export default function About() {
  return (
    <>
      <h1>About this project</h1>
      <Card icon="📘" title="AI-Based Smart Farming Assistant">
        <p>
          An academic final-year prototype that brings three decision-support modules together for
          farmers: crop recommendation, leaf disease detection and smart irrigation planning.
        </p>
        <h3>Project flow</h3>
        <ul className="tip-list">
          <li>Soil test + weather → machine learning classifier → recommended crop</li>
          <li>Leaf image → CNN (or labelled demo classifier) → disease, severity, care steps</li>
          <li>Soil moisture + crop + soil type + weather → irrigation method and schedule</li>
          <li>All modules → dashboard and saved history</li>
        </ul>
        <h3>Technology</h3>
        <ul className="tip-list">
          <li>Frontend: React, Vite, React Router, responsive CSS</li>
          <li>Backend: Python, Flask, REST APIs with JSON responses</li>
          <li>Machine learning: Pandas, NumPy, scikit-learn, TensorFlow/Keras, OpenCV</li>
          <li>Database: SQLite (schema in database/schema.sql)</li>
        </ul>
        <p className="disclaimer">
          The bundled datasets are synthetic samples for demonstration. All outputs are decision support
          only and must be verified with a qualified agricultural expert before acting on them.
        </p>
      </Card>
    </>
  )
}
