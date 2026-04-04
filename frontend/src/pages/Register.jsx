import { useState } from "react"
import { useNavigate } from "react-router-dom"
import axios from "axios"

const API = "http://localhost:8000"

const STEPS = ["Phone", "Verify OTP", "Coverage", "UPI ID"]

const CITIES = ["mumbai", "delhi", "bengaluru", "hyderabad", "chennai", "dehradun"]
const PINCODES = {
  mumbai: ["400017", "400053", "400069", "400001"],
  delhi: ["110001", "110075", "110092"],
  bengaluru: ["560034", "560001"],
  hyderabad: ["500001"],
  chennai: ["600001"],
  dehradun: ["248001"],
}

const TIERS = [
  { id: "starter", name: "Starter", premium: "₹29", cap: "₹700/week", desc: "Part-time workers, low-risk zones" },
  { id: "shield", name: "Shield", premium: "₹49", cap: "₹1,400/week", desc: "Full-time workers, moderate risk" },
  { id: "shield_pro", name: "Shield Pro", premium: "₹89", cap: "₹2,500/week", desc: "Full-time, flood/AQI prone zones" },
]

export default function Register() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [workerId, setWorkerId] = useState(null)

  const [form, setForm] = useState({
    phone: "", password: "", name: "", partner_id: "", platform: "zomato",
    city: "mumbai", pincode: "400017",
    dual_platform: false, tier: "shield",
    otp: "", upi_id: ""
  })

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  async function handleRegister() {
    setLoading(true); setError("")
    try {
      const res = await axios.post(`${API}/register`, {
        phone: form.phone, password: form.password, name: form.name,
        partner_id: form.partner_id, platform: form.platform,
        city: form.city, pincode: form.pincode,
        dual_platform: form.dual_platform, tier: form.tier,
        upi_id: form.upi_id || "pending@upi"
      })
      setWorkerId(res.data.worker_id)
      setStep(1)
    } catch (e) {
      setError(e.response?.data?.detail || "Registration failed. Try again.")
    }
    setLoading(false)
  }

  async function handleVerifyOTP() {
    setLoading(true); setError("")
    try {
      const res = await axios.post(`${API}/verify-otp`, { phone: form.phone, otp: form.otp })
      const id = res.data.worker?.id || workerId
      setWorkerId(id)
      setStep(2)
    } catch (e) {
      setError(e.response?.data?.detail || "Invalid OTP.")
    }
    setLoading(false)
  }

  async function handleFinish() {
    if (!form.upi_id) { setError("Please enter your UPI ID."); return }
    setLoading(true); setError("")
    try {
      await axios.post(`${API}/register`, {
        phone: form.phone, password: form.password, name: form.name,
        partner_id: form.partner_id, platform: form.platform,
        city: form.city, pincode: form.pincode,
        dual_platform: form.dual_platform, tier: form.tier,
        upi_id: form.upi_id
      })
      localStorage.setItem("user", JSON.stringify({id: workerId, role: "worker", name: form.name}))
      navigate(`/dashboard/${workerId}`)
    } catch {
      navigate(`/dashboard/${workerId}`)
    }
    setLoading(false)
  }

  return (
    <div className="page flex items-center justify-center p-4">
      <div className="w-full max-w-md animate-slide-up relative z-10">

        {/* Logo / Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-3 mb-2 group">
            <div className="w-10 h-10 rounded-lg bg-brand-red flex items-center justify-center text-white text-xl font-bold shadow-md">G</div>
            <span className="h1 text-2xl">ClaimPulse</span>
          </div>
          <p className="label-sm tracking-wide text-brand-dark">Parametric income protection</p>
        </div>

        {/* Step indicator */}
        <div className="flex items-center gap-2 mb-8 relative px-2">
          <div className="absolute top-1/2 left-6 right-6 h-0.5 bg-brand-border -translate-y-1/2 z-0 hidden sm:block"></div>
          {STEPS.map((s, i) => (
            <div key={i} className="flex-1 flex flex-col items-center gap-2 relative z-10">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold transition-all shadow-sm ${i <= step ? "bg-brand-red text-white border-2 border-white ring-2 ring-brand-red/20 scale-110" : "bg-white border border-brand-border text-slate-400"}`}>
                {i < step ? "✓" : i + 1}
              </div>
              <span className={`text-xs font-semibold tracking-wide hidden sm:block ${i === step ? "text-slate-900" : i < step ? "text-brand-red" : "text-slate-400"}`}>{s}</span>
            </div>
          ))}
        </div>

        {error && (
          <div className="mb-6 alert-card text-brand-darkest text-sm flex items-start gap-3 animate-fade-in shadow-sm">
            <span className="text-lg">⚠️</span>
            <p className="mt-0.5">{error}</p>
          </div>
        )}

        <div className="card shadow-xl p-0 overflow-hidden">
          {/* Subtle highlight line */}
          <div className="h-1 bg-brand-red w-full"></div>

          {/* Step 0 — Phone + Basic Info */}
          {step === 0 && (
            <div className="flex flex-col gap-5 p-6 animate-fade-in">
              <h2 className="h2 mb-2">Create your account</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="label-sm mb-1.5 block">Full Name</label>
                  <input className="input" placeholder="Ramesh Kumar" value={form.name} onChange={e => set("name", e.target.value)} />
                </div>
                <div>
                  <label className="label-sm mb-1.5 block">Mobile Number</label>
                  <input className="input" placeholder="9876543210" value={form.phone} onChange={e => set("phone", e.target.value)} />
                </div>
                <div>
                  <label className="label-sm mb-1.5 block">Password</label>
                  <input type="password" className="input" placeholder="••••••••" value={form.password} onChange={e => set("password", e.target.value)} />
                </div>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label-sm mb-1.5 block">Platform ID</label>
                    <input className="input uppercase" placeholder="ZMT123" value={form.partner_id} onChange={e => set("partner_id", e.target.value.toUpperCase())} />
                  </div>
                  <div>
                    <label className="label-sm mb-1.5 block">Platform</label>
                    <select className="input appearance-none bg-white font-medium" value={form.platform} onChange={e => set("platform", e.target.value)}>
                      <option value="zomato">Zomato</option>
                      <option value="swiggy">Swiggy</option>
                      <option value="both">Both</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label-sm mb-1.5 block">City</label>
                    <select className="input capitalize appearance-none bg-white font-medium" value={form.city} onChange={e => { set("city", e.target.value); set("pincode", PINCODES[e.target.value]?.[0] || "") }}>
                      {CITIES.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="label-sm mb-1.5 block">Pin Code</label>
                    <select className="input appearance-none bg-white font-medium" value={form.pincode} onChange={e => set("pincode", e.target.value)}>
                      {(PINCODES[form.city] || []).map(p => <option key={p} value={p}>{p}</option>)}
                    </select>
                  </div>
                </div>
              </div>

              <div className="flex items-start gap-3 p-4 mt-2 bg-brand-blush rounded-xl border border-brand-border hover:border-brand-red transition-colors cursor-pointer" onClick={() => set("dual_platform", !form.dual_platform)}>
                <div className="mt-0.5">
                  <input type="checkbox" className="w-5 h-5 accent-brand-red cursor-pointer" checked={form.dual_platform} readOnly />
                </div>
                <div className="flex-1">
                  <label className="text-sm font-bold text-slate-800 cursor-pointer block mb-0.5">I work on both Zomato & Swiggy</label>
                  <p className="text-xs text-brand-dark">Dual platform workers receive a <span className="font-bold">10% premium discount</span>.</p>
                </div>
              </div>

              <button className={`btn-primary py-3.5 text-base uppercase tracking-wider ${loading || !form.phone || !form.password || !form.name || !form.partner_id ? 'opacity-50 cursor-not-allowed' : ''}`} onClick={handleRegister} disabled={loading || !form.phone || !form.password || !form.name || !form.partner_id}>
                {loading ? "Sending OTP..." : "Continue →"}
              </button>
              
              <p className="text-center text-xs font-bold text-slate-500 cursor-pointer hover:text-brand-red" onClick={() => navigate("/login")}>
                Already have an account? <span className="underline">Login here</span>
              </p>
            </div>
          )}

          {/* Step 1 — OTP */}
          {step === 1 && (
            <div className="flex flex-col gap-6 p-8 animate-fade-in text-center">
              <div className="w-16 h-16 rounded-full bg-brand-blush text-brand-red text-2xl flex items-center justify-center mx-auto shadow-sm border border-brand-border">💬</div>
              <div>
                <h2 className="h2 mb-2">Verify your number</h2>
                <p className="text-slate-600 text-sm">Enter the 6-digit OTP sent to <br/><span className="text-slate-900 font-bold mt-1 inline-block">+91 {form.phone}</span>.</p>
              </div>
              
              <div className="stat-card text-brand-darkest text-xs shadow-inner">
                <strong>💡 Demo Mode:</strong> OTP is always 123456
              </div>
              
              <input className="input text-3xl tracking-[0.5em] font-heading font-bold text-center h-16 bg-brand-blush/50" placeholder="••••••" maxLength={6} value={form.otp} onChange={e => set("otp", e.target.value)} />
              
              <button className={`btn-primary py-3.5 text-base uppercase tracking-wider ${loading || form.otp.length < 6 ? 'opacity-50 cursor-not-allowed' : ''}`} onClick={handleVerifyOTP} disabled={loading || form.otp.length < 6}>
                {loading ? "Verifying..." : "Verify & Continue"}
              </button>
              <button className="text-sm font-medium text-slate-500 hover:text-brand-red" onClick={() => setStep(0)}>← Change phone number</button>
            </div>
          )}

          {/* Step 2 — Coverage Tier */}
          {step === 2 && (
            <div className="flex flex-col gap-5 p-6 animate-fade-in bg-[#FAFAFA]">
              <div className="mb-2">
                <h2 className="h2 mb-1">Choose Coverage</h2>
                <p className="text-sm text-slate-500">Select the protection plan that fits your risk.</p>
              </div>
              
              <div className="flex flex-col gap-3">
                {TIERS.map(t => (
                  <button key={t.id} onClick={() => set("tier", t.id)} className={`group text-left p-4 rounded-xl border-2 transition-all duration-200 bg-white ${form.tier === t.id ? "border-brand-red shadow-[0_4px_12px_rgba(163,45,45,0.15)] ring-1 ring-brand-red/20" : "border-brand-border hover:border-brand-border-med"}`}>
                    
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-3">
                        <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${form.tier === t.id ? "border-brand-red bg-brand-blush" : "border-slate-300"}`}>
                          {form.tier === t.id && <div className="w-2.5 h-2.5 rounded-full bg-brand-red"></div>}
                        </div>
                        <span className="font-bold text-slate-900 text-lg">{t.name}</span>
                      </div>
                      <div className="text-right">
                        <span className={`font-bold text-xl ${form.tier === t.id ? "text-brand-red" : "text-slate-700"}`}>{t.premium}</span>
                        <span className="text-xs text-slate-500 ml-0.5">/wk</span>
                      </div>
                    </div>
                    
                    <div className="pl-8 space-y-1.5">
                      <div className="badge badge-blush mt-1">Up to {t.cap} payout</div>
                      <div className="text-slate-500 text-xs mt-2">{t.desc}</div>
                    </div>
                  </button>
                ))}
              </div>
              
              <button className="btn-primary mt-2 py-3.5 uppercase tracking-wider text-base" onClick={() => setStep(3)}>Continue to Payment →</button>
              <p className="label-sm text-center">Final premium dynamically adjusts to your zone risk.</p>
            </div>
          )}

          {/* Step 3 — UPI ID */}
          {step === 3 && (
            <div className="flex flex-col gap-6 p-6 animate-fade-in">
              <div>
                <h2 className="h2 mb-2">Payout Details</h2>
                <p className="text-slate-600 text-sm">ClaimPulse sends UPI payouts within 2 hours of an event.</p>
              </div>
              
              <div className="relative">
                <span className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 font-bold text-lg">₹</span>
                <input className="input pl-10 py-4 text-lg font-medium bg-brand-blush border-brand-border-med focus:border-brand-red" placeholder="ramesh@okhdfcbank" value={form.upi_id} onChange={e => set("upi_id", e.target.value)} />
              </div>
              
              <div className="stat-card mt-2">
                <h3 className="label-sm border-b border-brand-border pb-2 mb-2">Policy Summary</h3>
                <div className="space-y-2 mt-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-slate-600">Selected Plan</span>
                    <span className="font-bold text-slate-900">{TIERS.find(t=>t.id===form.tier)?.name}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-slate-600">Operating Zone</span>
                    <span className="font-medium text-slate-900 capitalize">{form.city} ({form.pincode})</span>
                  </div>
                  {form.dual_platform && (
                    <div className="flex justify-between text-sm pt-2 border-t border-brand-border">
                      <span className="text-slate-600">Discount Applied</span>
                      <span className="text-[10px] font-bold uppercase tracking-widest text-emerald-700 bg-emerald-100 border border-emerald-200 px-2 py-0.5 rounded-full">10% Multi-App</span>
                    </div>
                  )}
                </div>
              </div>
              
              <div className="mt-2">
                <button className={`btn-primary w-full py-4 text-base tracking-wide uppercase shadow-lg shadow-brand-red/20 ${loading || !form.upi_id ? 'opacity-50 cursor-not-allowed' : ''}`} onClick={handleFinish} disabled={loading || !form.upi_id}>
                  {loading ? "Activating Policy..." : "Activate Coverage 🛡️"}
                </button>
                <div className="flex items-center justify-center gap-1.5 text-xs text-slate-500 mt-4 font-bold uppercase tracking-widest">
                  <span className="text-emerald-600">✓</span> Bank-grade encryption
                </div>
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  )
}
