const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'
async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, { headers: { 'Content-Type': 'application/json' }, ...options })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || 'Something went wrong. Check that the API is running.')
  return data
}
export const api = {
  health: () => request('/api/health'),
  startScan: (url) => request('/api/scans', { method: 'POST', body: JSON.stringify({ url }) }),
  getScan: (id) => request(`/api/scans/${id}`),
  getScans: () => request('/api/scans'),
  file: (name) => `${BASE}/api/reports/${encodeURIComponent(name)}`,
  screenshot: (name) => `${BASE}/api/screenshots/${encodeURIComponent(name)}`,
}
