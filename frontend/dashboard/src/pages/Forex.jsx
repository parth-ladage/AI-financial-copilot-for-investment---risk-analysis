import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
} from 'recharts'
import {
  TrendingUp, TrendingDown, Activity, RefreshCw, Database, ArrowLeftRight,
} from 'lucide-react'
import { fetchStocks, fetchStockHistory, ingestStockData, predictForex } from '../api.js'

const PAIR_LABELS = {
  'EURUSD=X': { name: 'EUR/USD', flag: '🇪🇺🇺🇸' },
  'GBPUSD=X': { name: 'GBP/USD', flag: '🇬🇧🇺🇸' },
  'USDJPY=X': { name: 'USD/JPY', flag: '🇺🇸🇯🇵' },
  'AUDUSD=X': { name: 'AUD/USD', flag: '🇦🇺🇺🇸' },
  'USDCAD=X': { name: 'USD/CAD', flag: '🇺🇸🇨🇦' },
  'USDCHF=X': { name: 'USD/CHF', flag: '🇺🇸🇨🇭' },
  'XAUUSD=X': { name: 'XAU/USD', flag: '🥇' },
}

export default function Forex() {
  const queryClient = useQueryClient()
  const [chartTicker, setChartTicker] = useState('EURUSD=X')

  const { data: pairs, isLoading } = useQuery({
    queryKey: ['stocks', 'forex'],
    queryFn: () => fetchStocks('forex'),
  })

  const { data: chartHistory, isLoading: chartLoading } = useQuery({
    queryKey: ['stock-chart', chartTicker],
    queryFn: () => fetchStockHistory(chartTicker, 30),
  })

  const { data: prediction, isLoading: predictionLoading } = useQuery({
    queryKey: ['forex-predict', chartTicker],
    queryFn: () => predictForex(chartTicker, 5),
    enabled: !!chartTicker,
  })

  const ingestMutation = useMutation({
    mutationFn: () => ingestStockData(null, '1y', 'forex'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['stocks', 'forex'] })
      queryClient.invalidateQueries({ queryKey: ['stock-chart'] })
    },
  })

  const chartData = chartHistory?.length
    ? chartHistory.slice().reverse().map((d) => ({
        date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        rate: d.close,
      }))
    : []

  const availableTickers = pairs?.length
    ? pairs.map((s) => s.ticker)
    : Object.keys(PAIR_LABELS)

  const getPairInfo = (ticker) => PAIR_LABELS[ticker] || { name: ticker.replace('=X', ''), flag: '💱' }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="bg-gradient-to-r from-emerald-400 via-teal-400 to-cyan-300 bg-clip-text text-transparent">
              Forex Market
            </span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            Major currency pairs · Real-time exchange rates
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
          {ingestMutation.isPending ? 'Ingesting...' : 'Ingest Forex Data'}
        </button>
      </div>

      {/* Ingestion Result */}
      {ingestMutation.isSuccess && (
        <div className="glass-card p-4 border-l-4 border-gain animate-slide-up">
          <p className="text-sm text-gain font-medium">
            ✓ Ingested {ingestMutation.data.rows_inserted} rows for {ingestMutation.data.tickers_processed?.length} forex pairs
          </p>
        </div>
      )}
      {ingestMutation.isError && (
        <div className="glass-card p-4 border-l-4 border-loss animate-slide-up">
          <p className="text-sm text-loss font-medium">
            ✗ Forex ingestion failed — check backend logs
          </p>
        </div>
      )}

      {/* Rate Chart */}
      <div className="glass-card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4 gap-3">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <Activity className="w-5 h-5 text-emerald-400" />
            Exchange Rate — {getPairInfo(chartTicker).name}
          </h2>
          <div className="flex gap-1.5 flex-wrap">
            {availableTickers.map((t) => (
              <button
                key={t}
                onClick={() => setChartTicker(t)}
                className={`px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                  chartTicker === t
                    ? 'bg-emerald-600 text-white shadow-lg shadow-emerald-500/25'
                    : 'bg-white/5 text-surface-200/60 hover:text-white hover:bg-white/10'
                }`}
              >
                {getPairInfo(t).name}
              </button>
            ))}
          </div>
        </div>
        {chartLoading ? (
          <div className="h-[220px] flex items-center justify-center">
            <RefreshCw className="w-6 h-6 text-emerald-400 animate-spin" />
          </div>
        ) : chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="forexGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#10b981" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#10b981" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} domain={['dataMin', 'dataMax']} />
              <Tooltip
                contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '13px' }}
                labelStyle={{ color: '#94a3b8' }}
                formatter={(value) => [Number(value).toFixed(4), 'Rate']}
              />
              <Area type="monotone" dataKey="rate" stroke="#10b981" strokeWidth={2} fill="url(#forexGradient)" />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-[220px] flex items-center justify-center text-surface-200/40">
            <p>No chart data — click "Ingest Forex Data" to fetch</p>
          </div>
        )}
      </div>

      {/* Forex Pair Cards */}
      <div>
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <ArrowLeftRight className="w-5 h-5 text-emerald-400" />
          Tracked Currency Pairs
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
            {(pairs || []).map((pair) => {
              const info = getPairInfo(pair.ticker)
              return (
                <button
                  key={pair.ticker}
                  onClick={() => setChartTicker(pair.ticker)}
                  className="glass-card-hover p-5 text-left group"
                >
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xl">{info.flag}</span>
                      <span className="text-sm font-bold text-white">{info.name}</span>
                    </div>
                    {pair.change_pct != null && (
                      <span className={pair.change_pct >= 0 ? 'badge-gain' : 'badge-loss'}>
                        {pair.change_pct >= 0 ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                        {pair.change_pct >= 0 ? '+' : ''}{pair.change_pct?.toFixed(2)}%
                      </span>
                    )}
                  </div>
                  <p className="stat-value">
                    {pair.current_price ? pair.current_price.toFixed(4) : '—'}
                  </p>
                </button>
              )
            })}
            {(!pairs || pairs.length === 0) && (
              <div className="col-span-full glass-card p-8 text-center text-surface-200/40">
                <Database className="w-10 h-10 mx-auto mb-3 opacity-30" />
                <p className="font-medium">No forex data yet</p>
                <p className="text-xs mt-1">Click "Ingest Forex Data" above to fetch live rates</p>
              </div>
            )}
          </div>
        )}
      </div>

      {prediction?.predictions?.length > 0 && (
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-emerald-400" />
            AI Rate Prediction — {getPairInfo(chartTicker).name}
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {prediction.predictions.map((item, index) => (
              <div key={index} className="glass-card p-4 text-center">
                <p className="text-xs text-surface-200/50 mb-1">Day {item.day}</p>
                <p className="font-mono font-bold text-primary-300">{item.price.toFixed(4)}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
