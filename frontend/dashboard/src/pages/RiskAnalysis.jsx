import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
} from 'recharts'
import { ShieldAlert, Activity, Gauge } from 'lucide-react'
import { fetchRiskMetrics, fetchStocks } from '../api.js'

export default function RiskAnalysis() {
  const [selectedTicker, setSelectedTicker] = useState(null)

  const { data: stocksData } = useQuery({
    queryKey: ['stocks', 'all'],
    queryFn: () => fetchStocks(),
  })

  const availableTickers = stocksData ? stocksData.map(s => s.ticker) : []

  useEffect(() => {
    if (availableTickers.length > 0 && !selectedTicker) {
      setSelectedTicker(availableTickers[0])
    }
  }, [availableTickers, selectedTicker])

  const { data: risk, isLoading } = useQuery({
    queryKey: ['risk', selectedTicker],
    queryFn: () => fetchRiskMetrics(selectedTicker),
    enabled: !!selectedTicker,
  })

  const riskBarData = risk ? [
    { name: 'VaR 95%', value: (risk.var_95 || 0) * 100 },
    { name: 'VaR 99%', value: (risk.var_99 || 0) * 100 },
    { name: 'Max DD', value: (risk.max_drawdown || 0) * 100 },
  ] : []

  const radarData = risk ? [
    { metric: 'Sharpe', value: Math.abs(risk.sharpe_ratio || 0), fullMark: 3 },
    { metric: 'Sortino', value: Math.abs(risk.sortino_ratio || 0), fullMark: 3 },
    { metric: 'Beta', value: Math.abs(risk.beta || 0), fullMark: 2 },
    { metric: 'VaR 95%', value: (risk.var_95 || 0) * 100, fullMark: 5 },
    { metric: 'Max DD', value: (risk.max_drawdown || 0) * 100, fullMark: 50 },
  ] : []

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="gradient-text whitespace-nowrap">Risk Intelligence</span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            VaR, Sharpe, Monte Carlo & portfolio risk metrics
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          {availableTickers.map((t) => (
            <button
              key={t}
              onClick={() => setSelectedTicker(t)}
              className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
                selectedTicker === t
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-500/25'
                  : 'glass-card text-surface-200/70 hover:text-white'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {/* Risk Metric Cards */}
      {risk && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="glass-card p-5">
            <div className="flex items-center gap-2 mb-2">
              <ShieldAlert className="w-4 h-4 text-rose-400" />
              <span className="text-xs text-surface-200/50">VaR (95%)</span>
            </div>
            <p className="stat-value text-rose-400">{((risk.var_95 || 0) * 100).toFixed(2)}%</p>
          </div>
          <div className="glass-card p-5">
            <div className="flex items-center gap-2 mb-2">
              <Gauge className="w-4 h-4 text-amber-400" />
              <span className="text-xs text-surface-200/50">Sharpe Ratio</span>
            </div>
            <p className="stat-value text-amber-400">{risk.sharpe_ratio?.toFixed(3) || '—'}</p>
          </div>
          <div className="glass-card p-5">
            <div className="flex items-center gap-2 mb-2">
              <Activity className="w-4 h-4 text-blue-400" />
              <span className="text-xs text-surface-200/50">Beta</span>
            </div>
            <p className="stat-value text-blue-400">{risk.beta?.toFixed(3) || '—'}</p>
          </div>
          <div className="glass-card p-5">
            <div className="flex items-center gap-2 mb-2">
              <ShieldAlert className="w-4 h-4 text-red-400" />
              <span className="text-xs text-surface-200/50">Max Drawdown</span>
            </div>
            <p className="stat-value text-red-400">{((risk.max_drawdown || 0) * 100).toFixed(2)}%</p>
          </div>
        </div>
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Risk Breakdown</h3>
          {riskBarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={riskBarData}>
                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} />
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px' }} />
                <Bar dataKey="value" fill="#f43f5e" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-surface-200/40">
              Select a ticker to see risk metrics
            </div>
          )}
        </div>

        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Risk Radar</h3>
          {radarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="metric" tick={{ fontSize: 11, fill: '#94a3b8' }} />
                <PolarRadiusAxis tick={false} axisLine={false} />
                <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.2} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-surface-200/40">
              Loading radar chart...
            </div>
          )}
        </div>
      </div>

      {/* Monte Carlo */}
      {risk && (
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Monte Carlo Simulation (10,000 paths)</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-4 rounded-xl bg-rose-500/10 border border-rose-500/20">
              <p className="text-xs text-surface-200/50 mb-1">5th Percentile</p>
              <p className="font-mono font-bold text-rose-400">${risk.monte_carlo_5th?.toFixed(2) || '—'}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-primary-500/10 border border-primary-500/20">
              <p className="text-xs text-surface-200/50 mb-1">Median</p>
              <p className="font-mono font-bold text-primary-400">${risk.monte_carlo_median?.toFixed(2) || '—'}</p>
            </div>
            <div className="text-center p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
              <p className="text-xs text-surface-200/50 mb-1">95th Percentile</p>
              <p className="font-mono font-bold text-emerald-400">${risk.monte_carlo_95th?.toFixed(2) || '—'}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
