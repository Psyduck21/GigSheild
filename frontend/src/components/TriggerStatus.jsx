import { useEffect, useState } from "react"
import axios from "axios"

const API = "http://localhost:8000"

const EVENT_CONFIG = {
  rainfall: { icon: "🌧️", label: "Rainfall", unit: "mm/hr", warn: 20, trigger: 50 },
  heat: { icon: "🌡️", label: "Heat", unit: "°C", warn: 40, trigger: 44 },
  aqi: { icon: "😷", label: "AQI", unit: "", warn: 300, trigger: 400 },
  flood: { icon: "🌊", label: "Flood Risk", unit: "%", warn: 40, trigger: 80 },
  civic: { icon: "🚫", label: "Civic Setup", unit: "", warn: 1, trigger: 1 }
}

export default function TriggerStatus({ city }) {
  const [data, setData] = useState(null)

  useEffect(() => {
    if (!city) return
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/trigger_status/${city.toLowerCase()}`)
        setData(res.data)
      } catch { /* silent */ }
    }
    fetch()
    const iv = setInterval(fetch, 10000)
    return () => clearInterval(iv)
  }, [city])

  if (!data) return (
    <div className="card p-4 animate-pulse">
      <div className="h-4 w-32 bg-slate-100 rounded mb-4"></div>
      <div className="grid grid-cols-5 gap-2">
        {[1,2,3,4,5].map(i => <div key={i} className="h-16 bg-slate-50 rounded-xl"></div>)}
      </div>
    </div>
  )

  const activeTriggers = Object.keys(EVENT_CONFIG).filter(k => {
    const v = data?.signals?.[k] || 0
    return v >= EVENT_CONFIG[k].warn
  }).length

  return (
    <div className="card shadow-sm p-0 overflow-hidden relative">
      <div className="p-4 relative z-10">
        <div className="flex items-center justify-between mb-4 border-b border-brand-border pb-3">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-brand-red animate-pulse shadow-sm"></span>
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-widest leading-none">Live Zone Risk</h3>
          </div>
          <span className="text-[10px] text-brand-darkest font-mono bg-brand-blush px-2 py-0.5 rounded border border-brand-border capitalize tracking-wider font-bold">{city}</span>
        </div>

        <div className="grid grid-cols-5 gap-2">
          {Object.entries(EVENT_CONFIG).map(([key, config]) => {
            const val = data?.signals?.[key] || 0
            const state = val >= config.trigger ? "critical" : val >= config.warn ? "warn" : "normal"
            
            return (
              <div key={key} className={`flex flex-col items-center justify-center p-2 rounded-xl transition-all duration-300 relative overflow-hidden group/item
                ${state === 'critical' ? 'bg-red-50 border border-brand-red shadow-sm' : 
                  state === 'warn' ? 'bg-brand-blush border border-brand-mid' : 
                  'bg-white border border-slate-200 hover:border-slate-300'}`}
              >
                <div className="text-lg mb-1">{config.icon}</div>
                
                <div className="text-center relative z-10">
                  <p className={`text-xs font-heading font-bold ${state === 'critical' ? 'text-brand-red' : state === 'warn' ? 'text-brand-darkest' : 'text-slate-600'}`}>
                    {val === true ? "ON" : val === false ? "OFF" : (
                      typeof val === 'number' && val > 0 ? val.toFixed(0) : "0"
                    )}
                    <span className="text-[9px] font-medium opacity-70 ml-0.5">{config.unit}</span>
                  </p>
                  <p className="text-[9px] font-medium mt-0.5 text-slate-500">{config.label}</p>
                </div>
              </div>
            )
          })}
        </div>
        
        {activeTriggers > 0 && (
          <div className="mt-4 p-2.5 bg-brand-blush border border-brand-mid rounded-lg text-[10px] font-bold uppercase tracking-wider text-brand-darkest text-center shadow-sm">
            Elevated risk detected in your zone
          </div>
        )}
      </div>
    </div>
  )
}
