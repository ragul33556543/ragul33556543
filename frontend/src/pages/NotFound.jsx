import { Link } from 'react-router-dom'
import Card from '../components/Card'

export default function NotFound() {
  return (
    <Card icon="🚜" title="Page not found">
      <p className="muted">The page you were looking for does not exist.</p>
      <Link className="btn" to="/dashboard">Go to dashboard</Link>
    </Card>
  )
}
