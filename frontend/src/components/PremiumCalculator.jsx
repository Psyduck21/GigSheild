import { useState, useEffect } from "react"

export default function PremiumCalculator() {
  const [baseLimit, setBaseLimit] = useState(1400)
  const [riskFactor, setRiskFactor] = useState(1.0)
  const [tier, setTier] = useState("shield")
  const [premium, setPremium] = useState(49)

  useEffect(() => {
    const base = tier === "starter" ? 29 : tier === "shield_pro" ? 89 : 49
    setPremium(base * riskFactor)
    setBaseLimit(tier === "starter" ? 700 : tier === "shield_pro" ? 2500 : 1400)
  }, [riskFactor, tier])

  return (
    <div className="card shadow-lg p-6 max-w-sm mx-auto">
      <div className="flex items-center gap-2 mb-4 border-b border-brand-border pb-3">
        <div className="w-8 h-8 rounded-full bg-brand-red flex items-center justify-center text-white text-sm shadow-sm">🧮</div>
        <h3 className="h3 text-lg">Live Appraiser</h3>
      </div>
      
      <div className="space-y-5">
        <div>
          <label className="label-sm block mb-2">Coverage Tier</label>
          <div className="flex bg-brand-blush p-1 rounded-lg border border-brand-border relative z-0">
            <button onClick={() => setTier("starter")} className={`flex-1 py-1.5 text-xs font-bold uppercase tracking-widest rounded-md transition-all z-10 ${tier === 'starter' ? 'bg-white text-brand-red shadow-sm border border-brand-border-med' : 'text-slate-500 hover:text-slate-800'}`}>Low</button>
            <button onClick={() => setTier("shield")} className={`flex-1 py-1.5 text-xs font-bold uppercase tracking-widest rounded-md transition-all z-10 ${tier === 'shield' ? 'bg-white text-brand-red shadow-sm border border-brand-border-med' : 'text-slate-500 hover:text-slate-800'}`}>Mid</button>
            <button onClick={() => setTier("shield_pro")} className={`flex-1 py-1.5 text-xs font-bold uppercase tracking-widest rounded-md transition-all z-10 ${tier === 'shield_pro' ? 'bg-white text-brand-red shadow-sm border border-brand-border-med' : 'text-slate-500 hover:text-slate-800'}`}>Pro</button>
          </div>
        </div>

        <div>
           <div className="flex justify-between items-end mb-2">
            <label className="label-sm">Dynamic Risk Multiplier</label>
            <span className="text-xs font-bold text-brand-red">{riskFactor.toFixed(1)}x</span>
           </div>
           <input type="range" min="0.5" max="2.0" step="0.1" value={riskFactor} onChange={e => setRiskFactor(parseFloat(e.target.value))} 
             className="w-full accent-brand-red h-2 bg-slate-100 rounded-lg appearance-none cursor-pointer" />
           <div className="flex justify-between text-[9px] font-bold text-slate-400 uppercase tracking-widest mt-2 px-1">
             <span>Low Risk Base (0.5x)</span>
             <span>High Risk Surge (2.0x)</span>
           </div>
        </div>

        <div className="pt-4 border-t border-brand-border">
          <div className="flex justify-between items-center mb-1">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-widest">Protected Income</span>
            <span className="text-lg font-bold text-slate-900">₹{baseLimit}</span>
          </div>
          <div className="flex justify-between items-center bg-brand-blush p-3 rounded-lg border border-brand-mid mt-3">
            <span className="text-xs font-bold text-brand-darkest uppercase tracking-widest">Weekly Premium</span>
            <span className="text-2xl font-bold text-brand-red">₹{premium.toFixed(0)}</span>
          </div>
        </div>
      </div>
    </div>
  )
}
