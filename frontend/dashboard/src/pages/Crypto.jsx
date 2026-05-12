import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
} from 'recharts'
import {
  TrendingUp, TrendingDown, Activity, RefreshCw, Database, Bitcoin,
} from 'lucide-react'
import { fetchStocks, fetchStockHistory, ingestStockData, predictCrypto } from '../api.js'

export default function Crypto() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [chartTicker, setChartTicker] = useState('BTC-USD')

  const { data: cryptos, isLoading } = useQuery({
    queryKey: ['stocks', 'crypto'],
    queryFn: () => fetchStocks('crypto'),
  })

  const { data: chartHistory, isLoading: chartLoading } = useQuery({
    queryKey: ['stock-chart', chartTicker],
    queryFn: () => fetchStockHistory(chartTicker, 30),
  })

  const { data: prediction, isLoading: predictionLoading } = useQuery({
    queryKey: ['crypto-predict', chartTicker],
    queryFn: () => predictCrypto(chartTicker, 5),
    enabled: !!chartTicker,
  })

  const ingestMutation = useMutation({
    mutationFn: () => ingestStockData(null, '1y', 'crypto'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['stocks', 'crypto'] })
      queryClient.invalidateQueries({ queryKey: ['stock-chart'] })
    },
  })

  const chartData = chartHistory?.length
    ? chartHistory.slice().reverse().map((d) => ({
        date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        price: d.close,
      }))
    : []

  const availableTickers = cryptos?.length
    ? cryptos.map((s) => s.ticker)
    : ['BTC-USD', 'ETH-USD', 'BNB-USD', 'SOL-USD', 'XRP-USD', 'ADA-USD']

  const formatPrice = (price) => {
    if (!price) return '—'
    if (price >= 1) return `$${price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
    return `$${price.toFixed(6)}`
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="bg-gradient-to-r from-amber-400 via-orange-400 to-yellow-300 bg-clip-text text-transparent">
              Cryptocurrency
            </span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            Real-time crypto prices powered by AI · Updated live
          </p>
        </div>
        <button
          onClick={() => ingestMutation.mutate()}
          disabled={ingestMutation.isPending}
          className="btn-primary flex items-center gap-2 text-sm"
        >
          {ingestMutation.isPending ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <Database className="w-4 h-4" />
          )}
          {ingestMutation.isPending ? 'Ingesting...' : 'Ingest Crypto Data'}
        </button>
      </div>

      {/* Ingestion Result */}
      {ingestMutation.isSuccess && (
        <div className="glass-card p-4 border-l-4 border-gain animate-slide-up">
          <p className="text-sm text-gain font-medium">
            ✓ Ingested {ingestMutation.data.rows_inserted} rows for {ingestMutation.data.tickers_processed?.length} crypto tickers
          </p>
        </div>
      )}
      {ingestMutation.isError && (
        <div className="glass-card p-4 border-l-4 border-loss animate-slide-up">
          <p className="text-sm text-loss font-medium">
            ✗ Crypto ingestion failed — check backend logs
          </p>
        </div>
      )}

      {/* Price Chart */}
      <div className="glass-card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4 gap-3">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <Activity className="w-5 h-5 text-amber-400" />
            Crypto Trend — {chartTicker}
          </h2>
          <div className="flex gap-1.5 flex-wrap">
            {availableTickers.map((t) => (
              <button
                key={t}
                onClick={() => setChartTicker(t)}
                className={`px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                  chartTicker === t
                    ? 'bg-amber-600 text-white shadow-lg shadow-amber-500/25'
                    : 'bg-white/5 text-surface-200/60 hover:text-white hover:bg-white/10'
                }`}
              >
                {t.replace('-USD', '')}
              </button>
            ))}
          </div>
        </div>
        {chartLoading ? (
          <div className="h-[220px] flex items-center justify-center">
            <RefreshCw className="w-6 h-6 text-amber-400 animate-spin" />
          </div>
        ) : chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="cryptoGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#f59e0b" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#f59e0b" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} domain={['dataMin - 5', 'dataMax + 5']} />
              <Tooltip
                contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '13px' }}
                labelStyle={{ color: '#94a3b8' }}
                formatter={(value) => [`$${Number(value).toLocaleString('en-US', { minimumFractionDigits: 2 })}`, 'Price']}
              />
              <Area type="monotone" dataKey="price" stroke="#f59e0b" strokeWidth={2} fill="url(#cryptoGradient)" />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-[220px] flex items-center justify-center text-surface-200/40">
            <p>No chart data — click "Ingest Crypto Data" to fetch</p>
          </div>
        )}
      </div>

      {/* Crypto Cards */}
      <div>
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <Bitcoin className="w-5 h-5 text-amber-400" />
          Tracked Cryptocurrencies
        </h2>
        {isLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="glass-card p-5">
                <div className="skeleton h-4 w-20 mb-3" />
                <div className="skeleton h-8 w-32" />
              </div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {(cryptos || []).map((asset) => (
              <button
                key={asset.ticker}
                onClick={() => navigate(`/stock/${asset.ticker}`)}
                className="glass-card-hover p-5 text-left group"
              >
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-500 to-orange-400 flex items-center justify-center">
                      <Bitcoin className="w-4 h-4 text-white" />
                    </div>
                    <span className="text-sm font-bold text-white">{asset.ticker.replace('-USD', '')}</span>
                  </div>
                  {asset.change_pct != null && (
                    <span className={asset.change_pct >= 0 ? 'badge-gain' : 'badge-loss'}>
                      {asset.change_pct >= 0 ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                      {asset.change_pct >= 0 ? '+' : ''}{asset.change_pct?.toFixed(2)}%
                    </span>
                  )}
                </div>
                <p className="stat-value">{formatPrice(asset.current_price)}</p>
              </button>
            ))}
            {(!cryptos || cryptos.length === 0) && (
              <div className="col-span-full glass-card p-8 text-center text-surface-200/40">
                <Database className="w-10 h-10 mx-auto mb-3 opacity-30" />
                <p className="font-medium">No crypto data yet</p>
                <p className="text-xs mt-1">Click "Ingest Crypto Data" above to fetch live prices</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* AI Prediction */}
      {prediction?.predictions?.length > 0 && (
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-amber-400" />
            AI Price Prediction — {chartTicker.replace('-USD', '')}
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {prediction.predictions.map((item, index) => (
              <div key={index} className="glass-card p-4 text-center">
                <p className="text-xs text-surface-200/50 mb-1">Day {item.day}</p>
                <p className="font-mono font-bold text-primary-300">${item.price.toFixed(2)}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
