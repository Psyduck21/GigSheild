import { useEffect, useState } from "react"
import { useParams, Link } from "react-router-dom"
import axios from "axios"
import TriggerStatus from "../components/TriggerStatus"

const API = "http://localhost:8000"

export default function WorkerDashboard() {
  const { workerId } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  async function fetchWorker() {
    try {
      const res = await axios.get(`${API}/worker/${workerId}`)
      setData(res.data)
    } catch { /* ignore */ }
    setLoading(false)
  }

  useEffect(() => {
    fetchWorker()
    const iv = setInterval(fetchWorker, 10000)
    return () => clearInterval(iv)
  }, [workerId])

  if (loading) return (
    <div className="page flex items-center justify-center">
      <div className="text-center">
        <div className="w-12 h-12 border-4 border-brand-border border-t-brand-red rounded-full animate-spin mx-auto mb-4"></div>
        <p className="label-sm">Loading ClaimPulse...</p>
      </div>
    </div>
  )

  if (!data) return (
    <div className="page flex items-center justify-center p-6 text-center">
      <div className="card p-8 w-full max-w-sm">
        <div className="text-4xl mb-4">⚠️</div>
        <h2 className="h2 mb-2">Worker Not Found</h2>
        <p className="text-slate-500 text-sm mb-6">We couldn't load your account details.</p>
        <Link to="/login" className="btn-secondary w-full">Return to Login</Link>
      </div>
    </div>
  )

  const { worker, policy, this_week, notifications } = data

  return (
    <div className="page max-w-md mx-auto bg-[#F9FAFB] shadow-[0_0_40px_rgba(0,0,0,0.05)] border-x border-slate-200 min-h-screen pb-10">
      
      {/* Topbar */}
      <div className="bg-brand-red px-5 py-6 rounded-b-[2rem] shadow-sm mb-6 pb-8 relative">
        <div className="flex justify-between items-start mb-6">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full bg-brand-darkest flex items-center justify-center text-white text-lg font-bold shadow-inner">
              {worker.name.charAt(0)}
            </div>
            <div>
              <h1 className="text-white font-heading font-bold text-xl tracking-tight leading-none mb-1">{worker.name}</h1>
              <p className="text-brand-border text-xs font-medium uppercase tracking-widest">{worker.platform} Partner</p>
            </div>
          </div>
          <Link to="/login" className="text-white/80 hover:text-white bg-brand-dark px-3 py-1.5 rounded-full text-[10px] font-bold uppercase tracking-widest transition-colors shadow-inner" onClick={() => localStorage.removeItem("user")}>
            Logout
          </Link>
        </div>

        <div className="bg-white rounded-2xl p-5 shadow-lg relative -mb-16">
          <div className="flex justify-between items-start mb-4 border-b border-slate-100 pb-4">
            <div>
              <p className="label-sm mb-1">Status</p>
              <span className="badge badge-red uppercase tracking-widest font-bold shadow-sm">{policy.status}</span>
            </div>
            <div className="text-right">
              <p className="label-sm mb-1">Coverage</p>
              <p className="font-bold text-slate-900 border border-brand-border px-2 py-0.5 rounded-md text-sm">{policy.tier}</p>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3 text-center">
            <div>
              <p className="text-xs text-slate-500 font-medium mb-1">Total Limit</p>
              <p className="font-bold text-slate-900">₹{policy.weekly_cap}</p>
            </div>
            <div className="border-x border-slate-100">
              <p className="text-xs text-slate-500 font-medium mb-1">Protected</p>
              <p className="font-bold text-brand-red">₹{this_week.income_protected}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500 font-medium mb-1">Premium</p>
              <p className="font-bold text-slate-900">₹{policy.weekly_premium.toFixed(0)}</p>
            </div>
          </div>
        </div>
      </div>

      <div className="px-5 mt-[4.5rem] space-y-6">
        
        {/* Trigger Status Component */}
        <TriggerStatus city={worker.city} />

        {/* Notifications */}
        <div>
          <div className="flex justify-between items-center mb-3">
            <h3 className="label-sm">Recent Alerts</h3>
            {notifications.length > 0 && <span className="w-5 h-5 rounded-full bg-brand-red text-white text-[10px] font-bold flex items-center justify-center">{notifications.length}</span>}
          </div>
          
          <div className="space-y-3">
            {notifications.slice(0, 3).map(n => (
              <div key={n.id} className={`p-4 rounded-xl border transition-colors ${n.is_read ? 'bg-white border-slate-200' : 'bg-brand-blush border-brand-mid shadow-sm'}`}>
                <div className="flex items-start gap-3">
                  <div className={`mt-0.5 text-lg ${n.notification_type === 'trigger_alert' ? 'animate-bounce' : ''}`}>
                    {n.notification_type === 'trigger_alert' ? '🚨' : n.notification_type === 'payout_confirm' ? '💸' : 'ℹ️'}
                  </div>
                  <div>
                    <p className={`text-sm leading-relaxed ${n.is_read ? 'text-slate-600' : 'text-brand-darkest font-medium'}`}>{n.message}</p>
                    <p className="text-[10px] uppercase tracking-widest font-bold text-slate-400 mt-2">{new Date(n.sent_at).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</p>
                  </div>
                </div>
              </div>
            ))}
            {notifications.length === 0 && (
              <div className="text-center py-6 bg-white border border-slate-200 rounded-xl border-dashed">
                <p className="text-slate-400 text-sm font-medium">No alerts right now.</p>
              </div>
            )}
          </div>
        </div>

        {/* Quick Links */}
        <div className="grid grid-cols-2 gap-3 pb-8">
          <Link to={`/claims/${workerId}`} className="btn-primary py-3.5 shadow-sm">
            View Claims History
          </Link>
          <button className="btn-secondary py-3.5" onClick={() => alert("WhatsApp support initiated.")}>
            Help & Support
          </button>
        </div>

      </div>
    </div>
  )
}
