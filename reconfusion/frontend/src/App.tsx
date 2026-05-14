import { BrowserRouter, Routes, Route } from 'react-router-dom'
import QuickScan from './pages/QuickScan'
import ScanHistory from './pages/ScanHistory'
import { Shield, Activity } from 'lucide-react'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-black text-green-500">
        {/* Matrix background effect */}
        <div className="matrix-bg">
          <div className="absolute inset-0 bg-gradient-to-b from-transparent via-green-900/5 to-transparent"></div>
        </div>

        {/* Header */}
        <header className="relative z-10 border-b-2 border-red-600 bg-black/90 backdrop-blur">
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Shield className="w-10 h-10 text-red-500 animate-pulse" />
                <h1 className="text-3xl font-bold matrix-red-glow">
                  <span className="text-red-500">RECON</span>
                  <span className="text-green-500">FUSION</span>
                </h1>
              </div>
              <div className="flex items-center gap-2 text-sm">
                <Activity className="w-4 h-4 text-green-500 animate-pulse" />
                <span className="text-green-500">SYSTEM ONLINE</span>
              </div>
            </div>
          </div>
        </header>

        {/* Main content */}
        <main className="relative z-10 container mx-auto px-6 py-8">
          <Routes>
            <Route path="/" element={<QuickScan />} />
            <Route path="/history" element={<ScanHistory />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="relative z-10 border-t-2 border-red-600 bg-black/90 backdrop-blur mt-12">
          <div className="container mx-auto px-6 py-4 text-center text-xs text-green-500">
            <p>⚠️ AUTHORIZED USE ONLY | IST 4620 - PENETRATION TESTING ⚠️</p>
          </div>
        </footer>
      </div>
    </BrowserRouter>
  )
}

export default App
