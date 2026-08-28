import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'

const LINKS = [
  { to: '/', label: 'Home', end: true },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/crop-recommendation', label: 'Crop Recommendation' },
  { to: '/disease-detection', label: 'Disease Detection' },
  { to: '/irrigation', label: 'Irrigation' },
  { to: '/weather', label: 'Weather' },
  { to: '/history', label: 'History' },
  { to: '/about', label: 'About' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)

  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <Link className="brand" to="/" onClick={() => setOpen(false)}>
          <span aria-hidden="true">🌾</span> Smart Farming Assistant
        </Link>
        <button
          className="nav-toggle"
          type="button"
          aria-label="Toggle navigation"
          aria-expanded={open}
          onClick={() => setOpen((value) => !value)}
        >
          ☰
        </button>
        <div className={`nav-links ${open ? 'open' : ''}`}>
          {LINKS.map((link) => (
            <NavLink key={link.to} to={link.to} end={link.end} onClick={() => setOpen(false)}>
              {link.label}
            </NavLink>
          ))}
        </div>
      </div>
    </nav>
  )
}
