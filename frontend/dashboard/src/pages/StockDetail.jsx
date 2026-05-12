import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid,
} from 'recharts'
import { TrendingUp, TrendingDown, BarChart3, Layers } from 'lucide-react'
import { fetchStockHistory, fetchStockFeatures, predictStock } from '../api.js'

export default function StockDetail() {
  const { ticker } = useParams()

  const { data: history } = useQuery({
    queryKey: ['stock-history', ticker],
    queryFn: () => fetchStockHistory(ticker, 60),
    enabled: !!ticker,
  })

  const { data: prediction } = useQuery({
    queryKey: ['stock-predict', ticker],
    queryFn: () => predictStock(ticker, 5),
    enabled: !!ticker,
  })

  const chartData = (history || [])
    .slice()
    .reverse()
    .map((d) => ({
      date: d.date,
      close: d.close,
      high: d.high,
      low: d.low,
    }))

  const latest = history?.[0]
  const prev = history?.[1]
  const changePct = latest && prev ? ((latest.close - prev.close) / prev.close * 100) : 0

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-sm text-surface-200/50 font-medium mb-1">Stock Detail</p>
          <h1 className="text-3xl font-bold gradient-text">{ticker}</h1>
        </div>
        {latest && (
          <div className="text-right">
            <p className="stat-value">${latest.close?.toFixed(2)}</p>
            <span className={changePct >= 0 ? 'badge-gain' : 'badge-loss'}>
              {changePct >= 0 ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
              {changePct >= 0 ? '+' : ''}{changePct.toFixed(2)}%
            </span>
          </div>
        )}
      </div>

      {/* Price Chart */}
      <div className="glass-card p-6">
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-primary-400" />
          Price History (60 Days)
        </h2>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} axisLine={false} tickLine={false} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} domain={['dataMin - 2', 'dataMax + 2']} />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '13px' }} />
              <Line type="monotone" dataKey="close" stroke="#6366f1" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="high" stroke="#22c55e" strokeWidth={1} dot={false} opacity={0.4} />
              <Line type="monotone" dataKey="low" stroke="#ef4444" strokeWidth={1} dot={false} opacity={0.4} />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-[350px] flex items-center justify-center text-surface-200/40">
            <p>No price data available. Run data ingestion first via the API.</p>
          </div>
        )}
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-card p-5">
          <p className="text-xs text-surface-200/50 mb-1">Day High</p>
          <p className="stat-value text-gain">${latest?.high?.toFixed(2) || '—'}</p>
        </div>
        <div className="glass-card p-5">
          <p className="text-xs text-surface-200/50 mb-1">Day Low</p>
          <p className="stat-value text-loss">${latest?.low?.toFixed(2) || '—'}</p>
        </div>
        <div className="glass-card p-5">
          <p className="text-xs text-surface-200/50 mb-1">Volume</p>
          <p className="stat-value">{latest?.volume?.toLocaleString() || '—'}</p>
        </div>
      </div>

      {/* Prediction */}
      {prediction?.predictions?.length > 0 && (
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Layers className="w-5 h-5 text-primary-400" />
            AI Price Prediction ({prediction.horizon_days}-Day)
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {prediction.predictions.map((entry, i) => (
              <div key={i} className="glass-card p-4 text-center">
                <p className="text-xs text-surface-200/50 mb-1">Day {entry.day}</p>
                <p className="font-mono font-bold text-primary-300">${entry.price.toFixed(2)}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
