import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
} from 'recharts'
import {
  TrendingUp, TrendingDown, Activity, DollarSign,
  BarChart3, Shield, Newspaper, Bot, RefreshCw, Database,
  Bitcoin, ArrowLeftRight,
} from 'lucide-react'
import { fetchStocks, fetchStockHistory, ingestStockData } from '../api.js'

// Generate demo chart data with real dates
const generateDemoChart = () => {
  const data = []
  const today = new Date()
  for (let i = 29; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    data.push({
      date: d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      price: +(180 + Math.sin((30 - i) * 0.3) * 15 + Math.random() * 8).toFixed(2),
    })
  }
  return data
}

const DEMO_CHART = generateDemoChart()

const features = [
  { icon: BarChart3, title: 'Stock Prediction', desc: 'XGBoost ML engine', color: 'from-blue-500 to-cyan-400', route: '/stock/AAPL' },
  { icon: Shield, title: 'Risk Intelligence', desc: 'VaR & Monte Carlo', color: 'from-rose-500 to-orange-400', route: '/risk' },
  { icon: Newspaper, title: 'News Sentiment', desc: 'FinBERT NLP analysis', color: 'from-emerald-500 to-teal-400', route: '/sentiment' },
  { icon: Bot, title: 'AI Copilot', desc: 'RAG-powered insights', color: 'from-violet-500 to-purple-400', route: '/copilot' },
]

const ASSET_TABS = [
  { key: 'stock', label: 'Stocks', icon: DollarSign, color: 'primary' },
  { key: 'crypto', label: 'Crypto', icon: Bitcoin, color: 'amber' },
  { key: 'forex', label: 'Forex', icon: ArrowLeftRight, color: 'emerald' },
]

export default function Overview() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [chartTicker, setChartTicker] = useState('AAPL')
  const [activeTab, setActiveTab] = useState('stock')

  // Fetch summaries for active tab
  const { data: stocks, isLoading: stocksLoading } = useQuery({
    queryKey: ['stocks', activeTab],
    queryFn: () => fetchStocks(activeTab),
  })

  // Fetch chart data for selected ticker
  const { data: chartHistory, isLoading: chartLoading } = useQuery({
    queryKey: ['stock-chart', chartTicker],
    queryFn: () => fetchStockHistory(chartTicker, 30),
  })

  // Data ingestion mutation — ingests ALL asset types
  const ingestMutation = useMutation({
    mutationFn: () => ingestStockData(null, '1y'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['stocks'] })
      queryClient.invalidateQueries({ queryKey: ['stock-chart'] })
    },
  })

  // Build chart data from API response or fallback to demo
  const chartData = Array.isArray(chartHistory) && chartHistory.length
    ? chartHistory.slice().reverse().map((d) => ({
        date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        price: d.close,
      }))
    : DEMO_CHART

  // Tickers for chart selector
  const availableTickers = Array.isArray(stocks) && stocks.length
    ? stocks.map((s) => s.ticker)
    : ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'NVDA', 'META', 'JPM']

  const formatTickerLabel = (ticker) => {
    if (ticker.endsWith('-USD')) return ticker.replace('-USD', '')
    if (ticker.endsWith('=X')) return ticker.replace('=X', '').replace(/USD/g, '').length > 0 ? ticker.replace('=X', '').replace(/^(.{3})(.{3})$/, '$1/$2') : ticker
    return ticker
  }

  const formatPrice = (price, type) => {
    if (!price) return '—'
    if (type === 'forex') return price.toFixed(4)
    if (price >= 1) return `$${price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
    return `$${price.toFixed(6)}`
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="gradient-text">Market Overview</span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            Real-time insights powered by AI · Updated live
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
          {ingestMutation.isPending ? 'Ingesting Data...' : 'Ingest All Market Data'}
        </button>
      </div>

      {/* Ingestion Result */}
      {ingestMutation.isSuccess && (
        <div className="glass-card p-4 border-l-4 border-gain animate-slide-up">
          <p className="text-sm text-gain font-medium">
            ✓ Ingested {ingestMutation.data.rows_inserted} rows for {ingestMutation.data.tickers_processed?.length} tickers
          </p>
        </div>
      )}
      {ingestMutation.isError && (
        <div className="glass-card p-4 border-l-4 border-loss animate-slide-up">
          <p className="text-sm text-loss font-medium">
            ✗ Ingestion failed — check your database connection in .env
          </p>
        </div>
      )}

      {/* Feature Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {features.map(({ icon: Icon, title, desc, color, route }) => (
          <button
            key={title}
            onClick={() => navigate(route)}
            className="glass-card-hover p-5 text-left"
          >
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center mb-3 shadow-lg`}>
              <Icon className="w-5 h-5 text-white" />
            </div>
            <h3 className="font-semibold text-sm">{title}</h3>
            <p className="text-xs text-surface-200/50 mt-1">{desc}</p>
          </button>
        ))}
      </div>

      {/* Market Trend Chart */}
      <div className="glass-card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4 gap-3">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <Activity className="w-5 h-5 text-primary-400" />
            Market Trend — {chartTicker}
          </h2>
          <div className="flex gap-1.5 flex-wrap">
            {availableTickers.slice(0, 6).map((t) => (
              <button
                key={t}
                onClick={() => setChartTicker(t)}
                className={`px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                  chartTicker === t
                    ? 'bg-primary-600 text-white shadow-lg shadow-primary-500/25'
                    : 'bg-white/5 text-surface-200/60 hover:text-white hover:bg-white/10'
                }`}
              >
                {formatTickerLabel(t)}
              </button>
            ))}
          </div>
        </div>
        {chartLoading ? (
          <div className="h-[220px] flex items-center justify-center">
            <RefreshCw className="w-6 h-6 text-primary-400 animate-spin" />
          </div>
        ) : (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="gradientArea" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} domain={['dataMin - 5', 'dataMax + 5']} />
              <Tooltip
                contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '13px' }}
                labelStyle={{ color: '#94a3b8' }}
                formatter={(value) => [`$${Number(value).toFixed(2)}`, 'Price']}
              />
              <Area type="monotone" dataKey="price" stroke="#6366f1" strokeWidth={2} fill="url(#gradientArea)" />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Asset Grid with Tabs */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <DollarSign className="w-5 h-5 text-primary-400" />
            Tracked Assets
          </h2>
          <div className="flex bg-surface-800/80 rounded-xl p-1 gap-1">
            {ASSET_TABS.map(({ key, label, icon: TabIcon }) => (
              <button
                key={key}
                onClick={() => setActiveTab(key)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  activeTab === key
                    ? 'bg-primary-600 text-white shadow-lg'
                    : 'text-surface-200/60 hover:text-white hover:bg-white/5'
                }`}
              >
                <TabIcon className="w-3.5 h-3.5" />
                {label}
              </button>
            ))}
          </div>
        </div>
        {stocksLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="glass-card p-5">
                <div className="skeleton h-4 w-16 mb-3" />
                <div className="skeleton h-8 w-28" />
              </div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {(stocks || []).map((stock) => (
              <button
                key={stock.ticker}
                onClick={() => navigate(`/stock/${stock.ticker}`)}
                className="glass-card-hover p-5 text-left group"
              >
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-bold text-white">{formatTickerLabel(stock.ticker)}</span>
                  {stock.change_pct != null && (
                    <span className={stock.change_pct >= 0 ? 'badge-gain' : 'badge-loss'}>
                      {stock.change_pct >= 0 ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                      {stock.change_pct >= 0 ? '+' : ''}{stock.change_pct?.toFixed(2)}%
                    </span>
                  )}
                </div>
                <p className="stat-value">
                  {formatPrice(stock.current_price, stock.asset_type)}
                </p>
              </button>
            ))}
            {(!stocks || stocks.length === 0) && (
              <div className="col-span-full glass-card p-8 text-center text-surface-200/40">
                <Database className="w-10 h-10 mx-auto mb-3 opacity-30" />
                <p className="font-medium">No {activeTab} data yet</p>
                <p className="text-xs mt-1">Click "Ingest All Market Data" above to fetch live data</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
