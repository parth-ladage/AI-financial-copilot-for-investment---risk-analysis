import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || ''

const api = axios.create({
  baseURL: `${API_BASE}/api`,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// ── Stocks ────────────────────────────────────────────────────

export const fetchStocks = (assetType = null) => {
  const params = assetType ? { asset_type: assetType } : {}
  return api.get('/stocks', { params }).then(r => r.data)
}

export const fetchStockHistory = (ticker, limit = 60) =>
  api.get(`/stocks/${ticker}?limit=${limit}`).then(r => r.data)

export const fetchStockFeatures = (ticker, limit = 30) =>
  api.get(`/stocks/${ticker}/features?limit=${limit}`).then(r => r.data)

export const ingestStockData = (tickers, period = '1y', assetType = null) =>
  api.post('/stocks/ingest', { tickers, period, asset_type: assetType }).then(r => r.data)

export const predictStock = (ticker, horizon = 5) =>
  api.get(`/stocks/${ticker}/predict?horizon=${horizon}`).then(r => r.data)

// ── Risk ──────────────────────────────────────────────────────

export const fetchRiskMetrics = (ticker, period = '1y', simulations = 10000) =>
  api.get(`/risk/${ticker}?period=${period}&simulations=${simulations}`).then(r => r.data)

// ── Sentiment ─────────────────────────────────────────────────

export const fetchSentiment = (ticker) =>
  api.get(`/sentiment/${ticker}`).then(r => r.data)

// ── Copilot ───────────────────────────────────────────────────

export const queryCopilot = (query, ticker = null) =>
  api.post('/copilot/query', { query, ticker }).then(r => r.data)

// ── Alerts ────────────────────────────────────────────────────

export const fetchAlerts = () =>
  api.get('/alerts').then(r => r.data)

export const createAlert = (data) =>
  api.post('/alerts', data).then(r => r.data)

export const deleteAlert = (id) =>
  api.delete(`/alerts/${id}`)

export const checkAlerts = () =>
  api.get('/alerts/check').then(r => r.data)

export default api
