export default function Confidence({ value }) {
  const width = Math.max(0, Math.min(100, Number(value) || 0))
  return (
    <div>
      <strong>{width}% confidence</strong>
      <div className="confidence-bar" role="progressbar" aria-valuenow={width} aria-valuemin={0} aria-valuemax={100}>
        <span style={{ width: `${width}%` }} />
      </div>
    </div>
  )
}
