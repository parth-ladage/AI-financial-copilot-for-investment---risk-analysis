import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  ShieldAlert,
  Newspaper,
  MessageSquareText,
  Bell,
  Zap,
  Bitcoin,
  ArrowLeftRight,
} from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Overview' },
  { to: '/crypto', icon: Bitcoin, label: 'Crypto' },
  { to: '/forex', icon: ArrowLeftRight, label: 'Forex' },
  { to: '/risk', icon: ShieldAlert, label: 'Risk Analysis' },
  { to: '/sentiment', icon: Newspaper, label: 'Sentiment' },
  { to: '/copilot', icon: MessageSquareText, label: 'AI Copilot' },
  { to: '/alerts', icon: Bell, label: 'Alerts' },
]

export default function Sidebar() {
  return (
    <aside className="hidden lg:flex flex-col w-72 border-r border-white/5 bg-surface-800/40 backdrop-blur-xl">
      {/* Logo */}
      <div className="flex items-center gap-3 px-6 py-6 border-b border-white/5">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-indigo-400 flex items-center justify-center shadow-lg shadow-primary-500/30">
          <Zap className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-base font-bold tracking-tight">FinCopilot</h1>
          <p className="text-[11px] text-surface-200/50 font-medium">AI Investment Platform</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              isActive ? 'nav-link-active' : 'nav-link'
            }
          >
            <Icon className="w-5 h-5" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-4 py-4 border-t border-white/5">
        <div className="glass-card p-4 text-center">
          <p className="text-xs text-surface-200/50 mb-2">Powered by</p>
          <p className="text-sm font-semibold gradient-text">AI & Machine Learning</p>
          <p className="text-[10px] text-surface-200/40 mt-1">FinBERT · XGBoost · FAISS</p>
        </div>
      </div>
    </aside>
  )
}
