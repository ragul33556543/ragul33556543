const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

async function handle(response) {
  const contentType = response.headers.get('content-type') || ''
  const body = contentType.includes('application/json') ? await response.json() : { error: await response.text() }
  if (!response.ok) {
    const error = new Error(body.error || 'Request failed. Please try again.')
    error.fieldErrors = body.errors || {}
    error.status = response.status
    throw error
  }
  return body
}

async function getJson(path) {
  return handle(await fetch(`${BASE_URL}${path}`))
}

async function postJson(path, payload) {
  return handle(
    await fetch(`${BASE_URL}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  )
}

export const api = {
  health: () => getJson('/health'),
  crops: () => getJson('/crops'),
  cropModelInfo: () => getJson('/crop/model-info'),
  recommendCrop: (payload) => postJson('/crop/recommend', payload),
  diseaseModelInfo: () => getJson('/disease/model-info'),
  detectDisease: async (file) => {
    const form = new FormData()
    form.append('image', file)
    return handle(await fetch(`${BASE_URL}/disease/predict`, { method: 'POST', body: form }))
  },
  irrigationOptions: () => getJson('/irrigation/options'),
  recommendIrrigation: (payload) => postJson('/irrigation/recommend', payload),
  weather: (location) => getJson(`/weather${location ? `?location=${encodeURIComponent(location)}` : ''}`),
  weatherLocations: () => getJson('/weather/locations'),
  history: (limit = 50) => getJson(`/history?limit=${limit}`),
  recentActivity: () => getJson('/history/recent'),
}

export default api
