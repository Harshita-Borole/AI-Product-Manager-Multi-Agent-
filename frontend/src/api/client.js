import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export async function createRun(idea) {
  const { data } = await api.post('/runs', { idea })
  return data
}

export async function getRun(runId) {
  const { data } = await api.get(`/runs/${runId}`)
  return data
}

export async function listRuns() {
  const { data } = await api.get('/runs')
  return data
}

export async function resumeRun(runId, payload) {
  const { data } = await api.post(`/runs/${runId}/resume`, payload)
  return data
}

export function streamUrl(runId) {
  return `/api/runs/${runId}/stream`
}
