import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import axios from "axios"

const API = "http://localhost:8000"

export default function AdminDashboard() {
  const navigate = useNavigate()
  const [metrics, setMetrics] = useState(null)
  const [loading, setLoading] = useState(true)

  async function fetchAdmin() {
    try {
      const res = await axios.get(`${API}/admin/metrics`)
      setMetrics(res.data)
    } catch { /* ignore */ }
    setLoading(false)
  }

  useEffect(() => {
    fetchAdmin()
    const iv = setInterval(fetchAdmin, 10000)
    return () => clearInterval(iv)
  }, [])

  if (loading) return (
    <div className="page flex flex-col items-center justify-center min-h-screen">
      <div className="w-12 h-12 border-4 border-brand-border border-t-brand-red rounded-full animate-spin mx-auto mb-4"></div>
      <p className="label-sm">Loading Insurer Portal...</p>
    </div>
  )

  const m = metrics?.summary || { active_workers: 0, premiums_collected: 0, payouts_issued: 0, loss_ratio: 0 }
  const totalClaims = metrics?.claims?.total || 0
  return (
    <div className="min-h-screen bg-[#F9FAFB] text-slate-900 font-sans">
      
      {/* Topbar */}
      <div className="bg-brand-red px-6 py-4 flex justify-between items-center shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded bg-brand-darkest text-white flex items-center justify-center font-bold text-lg shadow-inner">G</div>
          <div>
            <h1 className="text-white font-bold tracking-wide">Insurer Dashboard</h1>
            <p className="text-brand-border text-[10px] uppercase tracking-widest font-medium">ClaimPulse Control Center</p>
          </div>
        </div>
        <div className="flex items-center gap-4">
          <span className="badge badge-blush font-bold tracking-widest text-[10px]">LIVE</span>
          <button onClick={() => { localStorage.removeItem("user"); navigate("/login") }} className="px-4 py-2 bg-brand-dark text-white text-xs font-bold uppercase tracking-widest rounded shadow-inner hover:bg-brand-darkest transition-colors">Logout</button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-6 space-y-6">

        {/* Global KPIs */}
        <div>
          <h2 className="label-sm mb-3">Global Platform Metrics</h2>
          <div className="grid grid-cols-4 gap-4">
            <div className="card p-5">
              <p className="text-slate-500 text-sm font-medium mb-1">Active Policies</p>
              <p className="text-3xl font-bold text-slate-900">{m.active_workers}</p>
              <p className="text-xs text-emerald-600 font-medium mt-2 flex items-center gap-1">↑ 4.2% from last week</p>
            </div>
            <div className="card p-5">
              <p className="text-slate-500 text-sm font-medium mb-1">Total Premiums</p>
              <p className="text-3xl font-bold text-brand-darkest">₹{m.premiums_collected.toLocaleString()}</p>
              <p className="text-xs text-emerald-600 font-medium mt-2 flex items-center gap-1">↑ 2.1% growth</p>
            </div>
            <div className="card p-5 border-l-4 border-l-brand-red">
              <p className="text-slate-500 text-sm font-medium mb-1">Payouts Processed</p>
              <p className="text-3xl font-bold text-brand-red">{totalClaims}</p>
              <p className="text-xs font-bold uppercase tracking-widest text-slate-400 mt-2">Zero-Touch Automation</p>
            </div>
            <div className="card p-5">
              <p className="text-slate-500 text-sm font-medium mb-1">Capital Disbursed</p>
              <p className="text-3xl font-bold text-slate-900">₹{m.payouts_issued.toLocaleString()}</p>
              <p className="text-xs text-brand-red font-bold tracking-widest uppercase mt-2">Via Razorpay UPI</p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-6">
          
          {/* AI Risk Forecast */}
          <div className="col-span-2">
            <h2 className="label-sm mb-3">Zone Disruption Forecast (Next 7 Days)</h2>
            <div className="card overflow-hidden">
              <div className="bg-slate-50 px-5 py-3 border-b border-slate-100 grid grid-cols-4 text-xs font-bold text-slate-500 uppercase tracking-widest">
                <div>City</div>
                <div>Risk Probability</div>
                <div>Predicted Claims</div>
                <div className="text-right">Exposure Alert</div>
              </div>
              <div className="divide-y divide-slate-100">
                <div className="grid grid-cols-4 px-5 py-4 items-center bg-brand-blush/30 hover:bg-brand-blush/50 transition-colors">
                  <div>
                    <p className="font-bold text-slate-900">Mumbai</p>
                    <p className="text-xs text-slate-500">Heavy Rain / Waterlogging</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-brand-red font-bold">84%</span>
                      <div className="flex-1 h-1.5 bg-brand-border rounded-full overflow-hidden">
                        <div className="h-full bg-brand-red w-[84%]"></div>
                      </div>
                    </div>
                  </div>
                  <div className="font-medium text-slate-700">~2,340 workers</div>
                  <div className="text-right">
                    <span className="badge badge-red shadow-sm animate-pulse-slow">₹8.4L Shortfall</span>
                  </div>
                </div>
                
                <div className="grid grid-cols-4 px-5 py-4 items-center hover:bg-slate-50 transition-colors">
                  <div>
                    <p className="font-bold text-slate-900">Delhi</p>
                    <p className="text-xs text-slate-500">Severe AQI Alert</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-brand-mid font-bold">71%</span>
                      <div className="flex-1 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                        <div className="h-full bg-brand-mid w-[71%]"></div>
                      </div>
                    </div>
                  </div>
                  <div className="font-medium text-slate-700">~1,890 workers</div>
                  <div className="text-right">
                    <span className="badge border border-brand-mid text-brand-dark bg-white">Within Reserve</span>
                  </div>
                </div>

                <div className="grid grid-cols-4 px-5 py-4 items-center hover:bg-slate-50 transition-colors">
                  <div>
                    <p className="font-bold text-slate-900">Bengaluru</p>
                    <p className="text-xs text-slate-500">Normal Conditions</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500 font-bold">18%</span>
                      <div className="flex-1 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                        <div className="h-full bg-slate-400 w-[18%]"></div>
                      </div>
                    </div>
                  </div>
                  <div className="font-medium text-slate-700">Minimal</div>
                  <div className="text-right">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-widest">Stable</span>
                  </div>
                </div>

                <div className="grid grid-cols-4 px-5 py-4 items-center hover:bg-slate-50 transition-colors">
                  <div>
                    <p className="font-bold text-slate-900">Dehradun</p>
                    <p className="text-xs text-slate-500">Normal Conditions</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500 font-bold">12%</span>
                      <div className="flex-1 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                        <div className="h-full bg-slate-400 w-[12%]"></div>
                      </div>
                    </div>
                  </div>
                  <div className="font-medium text-slate-700">~600 workers</div>
                  <div className="text-right">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-widest">Stable</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Fraud Security Center */}
          <div>
            <h2 className="label-sm mb-3">Fraud Detection Center</h2>
            <div className="card p-0 overflow-hidden">
              <div className="p-5 border-b border-brand-border bg-brand-blush">
                <div className="flex items-center gap-3 mb-2">
                  <div className="w-8 h-8 rounded-full bg-white border border-brand-border flex items-center justify-center shadow-sm">🛡️</div>
                  <h3 className="font-bold text-brand-darkest">Isolation Forest Engine</h3>
                </div>
                <p className="text-sm text-brand-dark mt-2 leading-relaxed">Multi-signal adversarial defense active. Evaluating 6 cross-validation parameters per claim.</p>
              </div>
              
              <div className="p-5 space-y-4">
                <div>
                  <div className="flex justify-between text-xs font-bold text-slate-500 uppercase tracking-widest mb-1">
                    <span>Auto-Approved (Rule Pass)</span>
                    <span className="text-slate-900">87.3%</span>
                  </div>
                  <div className="h-2 bg-slate-100 rounded-full overflow-hidden border border-slate-200">
                    <div className="h-full bg-emerald-500 w-[87.3%]"></div>
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs font-bold text-slate-500 uppercase tracking-widest mb-1">
                    <span>Silent Review (Pending)</span>
                    <span className="text-brand-mid">10.7%</span>
                  </div>
                  <div className="h-2 bg-slate-100 rounded-full overflow-hidden border border-slate-200">
                    <div className="h-full bg-brand-border-med w-[10.7%]"></div>
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs font-bold text-slate-500 uppercase tracking-widest mb-1">
                    <span>Rejected (Anomalous)</span>
                    <span className="text-brand-red">1.9%</span>
                  </div>
                  <div className="h-2 bg-slate-100 rounded-full overflow-hidden border border-slate-200">
                    <div className="h-full bg-brand-red w-[1.9%]"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

        </div>

      </div>
    </div>
  )
}
