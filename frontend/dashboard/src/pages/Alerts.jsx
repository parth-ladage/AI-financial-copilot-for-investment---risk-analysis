import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Bell, Trash2, Plus, Zap, Check } from 'lucide-react'
import { fetchAlerts, createAlert, deleteAlert, checkAlerts } from '../api.js'

export default function Alerts() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ ticker: '', alert_type: 'price', condition: 'gt', threshold: '' })

  const { data: alerts = [] } = useQuery({
    queryKey: ['alerts'],
    queryFn: fetchAlerts,
  })

  const createMutation = useMutation({
    mutationFn: createAlert,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts'] })
      setShowForm(false)
      setForm({ ticker: '', alert_type: 'price', condition: 'gt', threshold: '' })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: deleteAlert,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['alerts'] }),
  })

  const checkMutation = useMutation({
    mutationFn: checkAlerts,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['alerts'] }),
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    createMutation.mutate({ ...form, threshold: parseFloat(form.threshold) })
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">
            <span className="gradient-text">Alert System</span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            Set price, risk, and sentiment triggers
          </p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => checkMutation.mutate()} className="glass-card px-4 py-2 text-sm font-medium hover:bg-white/5 transition-colors flex items-center gap-2">
            <Zap className="w-4 h-4 text-warning" />
            Check Now
          </button>
          <button onClick={() => setShowForm(!showForm)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            New Alert
          </button>
        </div>
      </div>

      {/* Check Result */}
      {checkMutation.data && (
        <div className="glass-card p-4 border-l-4 border-warning">
          <p className="text-sm font-medium">
            <Zap className="w-4 h-4 inline mr-2 text-warning" />
            {checkMutation.data.triggered} alert(s) triggered
          </p>
        </div>
      )}

      {/* Create Form */}
      {showForm && (
        <form onSubmit={handleSubmit} className="glass-card p-6 space-y-4">
          <h3 className="font-semibold">Create Alert</h3>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
            <input
              placeholder="Ticker (e.g., AAPL)"
              value={form.ticker}
              onChange={(e) => setForm({ ...form, ticker: e.target.value.toUpperCase() })}
              className="input-field"
              required
            />
            <select
              value={form.alert_type}
              onChange={(e) => setForm({ ...form, alert_type: e.target.value })}
              className="input-field"
            >
              <option value="price">Price</option>
              <option value="risk">Risk (VaR)</option>
              <option value="sentiment">Sentiment</option>
            </select>
            <select
              value={form.condition}
              onChange={(e) => setForm({ ...form, condition: e.target.value })}
              className="input-field"
            >
              <option value="gt">Greater than</option>
              <option value="lt">Less than</option>
              <option value="eq">Equal to</option>
            </select>
            <input
              type="number"
              step="any"
              placeholder="Threshold"
              value={form.threshold}
              onChange={(e) => setForm({ ...form, threshold: e.target.value })}
              className="input-field"
              required
            />
          </div>
          <div className="flex gap-3">
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              Create Alert
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="glass-card px-4 py-2 text-sm hover:bg-white/5 transition-colors">
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Alert List */}
      <div className="space-y-3">
        {alerts.length === 0 ? (
          <div className="glass-card p-12 text-center text-surface-200/40">
            <Bell className="w-12 h-12 mx-auto mb-4 opacity-30" />
            <p>No alerts configured yet</p>
            <p className="text-xs mt-1">Create your first alert to get started</p>
          </div>
        ) : (
          alerts.map((alert) => (
            <div key={alert.id} className="glass-card p-5 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                  alert.triggered
                    ? 'bg-gain/20 text-gain'
                    : 'bg-primary-500/20 text-primary-400'
                }`}>
                  {alert.triggered ? <Check className="w-5 h-5" /> : <Bell className="w-5 h-5" />}
                </div>
                <div>
                  <p className="font-semibold text-sm">
                    {alert.ticker} — {alert.alert_type}
                    <span className="text-surface-200/50 font-normal ml-2">
                      {alert.condition === 'gt' ? '>' : alert.condition === 'lt' ? '<' : '='} {alert.threshold}
                    </span>
                  </p>
                  <p className="text-xs text-surface-200/40">
                    {alert.triggered
                      ? `Triggered at ${new Date(alert.triggered_at).toLocaleString()}`
                      : alert.is_active ? 'Active' : 'Inactive'}
                  </p>
                </div>
              </div>
              <button
                onClick={() => deleteMutation.mutate(alert.id)}
                className="p-2 rounded-lg text-surface-200/40 hover:text-loss hover:bg-loss/10 transition-colors"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
