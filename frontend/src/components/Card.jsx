export default function Card({ icon, title, subtitle, children, className = '' }) {
  return (
    <section className={`card ${className}`}>
      {(icon || title) && (
        <header className="card-title">
          {icon && <span className="card-icon" aria-hidden="true">{icon}</span>}
          <div>
            {title && <h2>{title}</h2>}
            {subtitle && <p className="muted" style={{ margin: 0 }}>{subtitle}</p>}
          </div>
        </header>
      )}
      {children}
    </section>
  )
}
