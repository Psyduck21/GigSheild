import { useState, useEffect } from "react"
import { useParams, Link } from "react-router-dom"
import axios from "axios"

const API = "http://localhost:8000"

export default function ClaimsHistory() {
  const { workerId } = useParams()
  const [claims, setClaims] = useState([])
  const [worker, setWorker] = useState(null)
  const [loading, setLoading] = useState(true)

  async function fetchDatas() {
    try {
      const res = await axios.get(`${API}/worker/${workerId}`)
      setWorker(res.data.worker)
      const cres = await axios.get(`${API}/claims/worker/${workerId}`)
      // Sort newest first
      setClaims(cres.data.claims.sort((a,b) => new Date(b.created_at) - new Date(a.created_at)))
    } catch { /* ignore */ }
    setLoading(false)
  }

  useEffect(() => { fetchDatas() }, [workerId])

  if (loading) return (
    <div className="page flex flex-col items-center justify-center min-h-screen">
      <div className="w-12 h-12 border-4 border-brand-border border-t-brand-red rounded-full animate-spin mx-auto mb-4"></div>
      <p className="label-sm">Loading Claim Records...</p>
    </div>
  )

  return (
    <div className="page max-w-md mx-auto bg-[#F9FAFB] min-h-screen pb-10 border-x border-slate-200">
      
      {/* Header */}
      <div className="bg-brand-red px-5 py-6 rounded-b-[2rem] shadow-sm mb-6 relative">
        <Link to={`/dashboard/${workerId}`} className="inline-flex items-center gap-2 text-white/80 hover:text-white mb-6 text-sm font-bold uppercase tracking-wide transition-colors">
          <span>←</span> Back
        </Link>
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-full bg-brand-darkest text-white flex items-center justify-center text-lg font-bold shadow-inner">
            {worker?.name?.[0] || "W"}
          </div>
          <div>
            <h1 className="text-white font-heading font-bold text-xl tracking-tight leading-none mb-1">Claim History</h1>
            <p className="text-brand-border text-xs font-medium uppercase tracking-widest">{worker?.name}</p>
          </div>
        </div>
      </div>

      <div className="px-5 space-y-4">
        {claims.length === 0 ? (
          <div className="text-center py-10 bg-white border border-slate-200 rounded-2xl border-dashed">
            <div className="text-4xl mb-3 opacity-50">🛡️</div>
            <p className="text-slate-500 font-medium">No claims on record.</p>
            <p className="text-xs text-slate-400 mt-1 uppercase tracking-widest">You have a clean history!</p>
          </div>
        ) : (
          <div className="relative">
            {/* Timeline line */}
            <div className="absolute left-[1.35rem] top-4 bottom-4 w-px bg-brand-border"></div>
            
            <div className="space-y-6 relative">
              {claims.map((claim, idx) => {
                const isApproved = claim.status === "approved"
                const isRejected = claim.status === "rejected"
                const isPending = claim.status === "pending"
                const date = new Date(claim.created_at)

                return (
                  <div key={claim.id} className="relative pl-12">
                    {/* Timeline dot */}
                    <div className={`absolute left-4 top-5 w-3 h-3 rounded-full border-2 bg-white -translate-x-1.5 z-10 
                      ${isApproved ? 'border-emerald-500 ring-2 ring-emerald-100' : 
                        isRejected ? 'border-brand-red ring-2 ring-brand-blush' : 
                        'border-slate-400'}`}>
                    </div>

                    <div className={`p-4 rounded-xl border transition-all ${isRejected ? 'bg-brand-blush border-brand-mid/50' : 'bg-white border-slate-200 shadow-sm'}`}>
                      <div className="flex justify-between items-start mb-3 border-b border-brand-border pb-3">
                        <div>
                          <p className="text-xs font-bold text-slate-500 uppercase tracking-widest">{date.toLocaleDateString('en-US', {month:'short', day:'numeric'})} • {date.toLocaleTimeString([],{hour:'2-digit', minute:'2-digit'})}</p>
                          <h3 className="font-bold text-slate-900 mt-1 capitalize">{claim.trigger_type} Event</h3>
                        </div>
                        <div className="text-right">
                          <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded border 
                            ${isApproved ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 
                              isRejected ? 'bg-white text-brand-red border-brand-red' : 
                              'bg-slate-50 text-slate-600 border-slate-200'}`}>
                            {claim.status}
                          </span>
                        </div>
                      </div>

                      <div className="grid grid-cols-2 gap-4 mb-3">
                        <div>
                          <p className="text-[10px] text-slate-500 uppercase tracking-widest font-bold mb-0.5">Claim Amount</p>
                          <p className="font-heading font-bold text-lg text-slate-900">₹{claim.payout_amount}</p>
                        </div>
                        {claim.fraud_score !== null && (
                          <div className="text-right">
                            <p className="text-[10px] text-slate-500 uppercase tracking-widest font-bold mb-0.5">Trust Score</p>
                            <div className="flex items-center justify-end gap-1.5">
                              <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                                <div className={`h-full rounded-full ${claim.fraud_score > 0.7 ? 'bg-brand-red' : claim.fraud_score > 0.4 ? 'bg-brand-mid' : 'bg-emerald-500'}`} style={{width: `${Math.max(0, 100 - (claim.fraud_score * 100))}%`}}></div>
                              </div>
                              <span className="text-xs font-bold text-slate-700">{Math.round((1 - claim.fraud_score) * 100)}</span>
                            </div>
                          </div>
                        )}
                      </div>

                      {isRejected && (
                        <div className="mt-2 bg-white p-3 rounded-lg border border-brand-border text-sm text-brand-dark shadow-sm">
                          <p className="font-medium text-brand-darkest text-xs uppercase tracking-widest mb-1">Automated Decision</p>
                          <p className="text-sm">Claim flagged by anti-fraud AI parameters. Trust score indicates high probability of anomalous reporting.</p>
                          <button className="mt-3 text-xs font-bold uppercase tracking-widest text-brand-red decoration-2 underline-offset-4 hover:underline">File Dispute →</button>
                        </div>
                      )}

                      {isApproved && (
                        <div className="mt-2 flex items-center justify-between bg-emerald-50 px-3 py-2 rounded-lg border border-emerald-100">
                          <span className="text-[10px] font-bold text-emerald-700 uppercase tracking-widest">Payout Confirmed</span>
                          <span className="text-emerald-600 text-sm">₹{claim.payout_amount}</span>
                        </div>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
