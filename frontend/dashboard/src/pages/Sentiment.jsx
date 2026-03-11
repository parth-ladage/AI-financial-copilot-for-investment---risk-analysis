import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell,
} from 'recharts'
import { Newspaper, ThumbsUp, ThumbsDown, Minus } from 'lucide-react'
import { fetchSentiment } from '../api.js'

const TICKERS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
const PIE_COLORS = ['#22c55e', '#ef4444', '#f59e0b']

export default function Sentiment() {
  const [selectedTicker, setSelectedTicker] = useState('AAPL')

  const { data: sentiment, isLoading } = useQuery({
    queryKey: ['sentiment', selectedTicker],
    queryFn: () => fetchSentiment(selectedTicker),
    enabled: !!selectedTicker,
  })

  const pieData = sentiment ? [
    { name: 'Positive', value: sentiment.positive_pct },
    { name: 'Negative', value: sentiment.negative_pct },
    { name: 'Neutral', value: sentiment.neutral_pct },
  ] : []

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">
            <span className="gradient-text">News Sentiment</span>
          </h1>
          <p className="text-surface-200/60 mt-1 text-sm">
            FinBERT-powered sentiment analysis of financial news
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          {TICKERS.map((t) => (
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

      {isLoading && (
        <div className="glass-card p-12 text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-400 mb-4" />
          <p className="text-surface-200/60">Analyzing news with FinBERT...</p>
        </div>
      )}

      {sentiment && (
        <>
          {/* Summary Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="glass-card p-5">
              <div className="flex items-center gap-2 mb-2">
                <Newspaper className="w-4 h-4 text-primary-400" />
                <span className="text-xs text-surface-200/50">Articles</span>
              </div>
              <p className="stat-value">{sentiment.total_articles}</p>
            </div>
            <div className="glass-card p-5">
              <div className="flex items-center gap-2 mb-2">
                <ThumbsUp className="w-4 h-4 text-gain" />
                <span className="text-xs text-surface-200/50">Positive</span>
              </div>
              <p className="stat-value text-gain">{sentiment.positive_pct}%</p>
            </div>
            <div className="glass-card p-5">
              <div className="flex items-center gap-2 mb-2">
                <ThumbsDown className="w-4 h-4 text-loss" />
                <span className="text-xs text-surface-200/50">Negative</span>
              </div>
              <p className="stat-value text-loss">{sentiment.negative_pct}%</p>
            </div>
            <div className="glass-card p-5">
              <div className="flex items-center gap-2 mb-2">
                <Minus className="w-4 h-4 text-warning" />
                <span className="text-xs text-surface-200/50">Neutral</span>
              </div>
              <p className="stat-value text-warning">{sentiment.neutral_pct}%</p>
            </div>
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="glass-card p-6">
              <h3 className="font-semibold mb-4">Sentiment Distribution</h3>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    outerRadius={90}
                    innerRadius={55}
                    dataKey="value"
                    paddingAngle={3}
                    stroke="none"
                  >
                    {pieData.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px' }} />
                </PieChart>
              </ResponsiveContainer>
              <div className="flex justify-center gap-4 mt-2">
                {pieData.map((d, i) => (
                  <div key={d.name} className="flex items-center gap-2 text-xs">
                    <div className="w-3 h-3 rounded-full" style={{ background: PIE_COLORS[i] }} />
                    {d.name}
                  </div>
                ))}
              </div>
            </div>

            <div className="glass-card p-6">
              <h3 className="font-semibold mb-4">Article Scores</h3>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={(sentiment.articles || []).slice(0, 10).map((a, i) => ({
                  name: `#${i + 1}`,
                  score: a.sentiment_score,
                  fill: a.sentiment_label === 'positive' ? '#22c55e' : a.sentiment_label === 'negative' ? '#ef4444' : '#f59e0b',
                }))}>
                  <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} domain={[0, 1]} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px' }} />
                  <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                    {(sentiment.articles || []).slice(0, 10).map((a, i) => (
                      <Cell key={i} fill={a.sentiment_label === 'positive' ? '#22c55e' : a.sentiment_label === 'negative' ? '#ef4444' : '#f59e0b'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Headlines */}
          <div className="glass-card p-6">
            <h3 className="font-semibold mb-4">Latest Headlines</h3>
            <div className="space-y-3 max-h-[400px] overflow-y-auto">
              {(sentiment.articles || []).map((article, i) => (
                <div key={i} className="flex items-start gap-3 p-3 rounded-xl hover:bg-white/5 transition-colors">
                  <span className={
                    article.sentiment_label === 'positive' ? 'badge-gain' :
                    article.sentiment_label === 'negative' ? 'badge-loss' : 'badge-neutral'
                  }>
                    {article.sentiment_label}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm truncate">{article.headline}</p>
                    <p className="text-xs text-surface-200/40 mt-1">
                      {article.source} · Score: {article.sentiment_score?.toFixed(3)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
