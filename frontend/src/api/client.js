import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: { 'Content-Type': 'application/json' },
})

export function formatApiError(error) {
  const data = error?.response?.data
  if (!data) return error?.message || 'Unexpected error'
  if (typeof data === 'string') return data
  if (data.detail) return String(data.detail)
  const parts = []
  for (const [key, value] of Object.entries(data)) {
    if (Array.isArray(value)) parts.push(`${key}: ${value.join(', ')}`)
    else parts.push(`${key}: ${value}`)
  }
  return parts.join('; ') || 'Request failed'
}

export default api
