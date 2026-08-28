export default function Field({ label, hint, error, children, htmlFor }) {
  return (
    <div className={`field ${error ? 'has-error' : ''}`}>
      <label htmlFor={htmlFor}>
        {label}
        {hint && <span className="hint">{hint}</span>}
      </label>
      {children}
      {error && <span className="error">{error}</span>}
    </div>
  )
}
