import { Route, Routes } from 'react-router-dom'
import Navbar from './components/Navbar'
import About from './pages/About'
import CropRecommendation from './pages/CropRecommendation'
import Dashboard from './pages/Dashboard'
import DiseaseDetection from './pages/DiseaseDetection'
import History from './pages/History'
import Home from './pages/Home'
import Irrigation from './pages/Irrigation'
import NotFound from './pages/NotFound'
import Weather from './pages/Weather'

export default function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="container">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/crop-recommendation" element={<CropRecommendation />} />
          <Route path="/disease-detection" element={<DiseaseDetection />} />
          <Route path="/irrigation" element={<Irrigation />} />
          <Route path="/weather" element={<Weather />} />
          <Route path="/history" element={<History />} />
          <Route path="/about" element={<About />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer className="footer">
        AI-Based Smart Farming Assistant · Prototype for academic demonstration · Recommendations are
        decision support, not a replacement for an agricultural expert.
      </footer>
    </div>
  )
}
