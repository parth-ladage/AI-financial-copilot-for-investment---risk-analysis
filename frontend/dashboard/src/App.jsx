import { Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar.jsx'
import Overview from './pages/Overview.jsx'
import StockDetail from './pages/StockDetail.jsx'
import RiskAnalysis from './pages/RiskAnalysis.jsx'
import Sentiment from './pages/Sentiment.jsx'
import Copilot from './pages/Copilot.jsx'
import Alerts from './pages/Alerts.jsx'
import Crypto from './pages/Crypto.jsx'
import Forex from './pages/Forex.jsx'

export default function App() {
  return (
    <div className="flex h-screen bg-surface-900 bg-grid">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-6 lg:p-8">
        <Routes>
          <Route path="/" element={<Overview />} />
          <Route path="/stock/:ticker" element={<StockDetail />} />
          <Route path="/crypto" element={<Crypto />} />
          <Route path="/forex" element={<Forex />} />
          <Route path="/risk" element={<RiskAnalysis />} />
          <Route path="/sentiment" element={<Sentiment />} />
          <Route path="/copilot" element={<Copilot />} />
          <Route path="/alerts" element={<Alerts />} />
        </Routes>
      </main>
    </div>
  )
}
