import { useState } from "react"
import { useNavigate, Link } from "react-router-dom"
import axios from "axios"

const API = "http://localhost:8000"

export default function Login() {
  const navigate = useNavigate()
  const [role, setRole] = useState("worker")
  const [formData, setFormData] = useState({ phone_or_username: "", password: "" })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError("")
    try {
      const res = await axios.post(`${API}/login`, { ...formData, role })
      const user = res.data
      localStorage.setItem("user", JSON.stringify(user))
      
      if (user.role === "admin") {
        navigate("/admin")
      } else {
        navigate(`/dashboard/${user.id}`)
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed")
    }
    setLoading(false)
  }

  return (
    <div className="page flex flex-col items-center justify-center min-h-screen px-6 bg-[#F9FAFB]">
      <div className="w-full max-w-sm relative z-10">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-white border border-brand-border shadow-md mb-6 relative group">
            <span className="text-3xl relative z-10">🛡️</span>
          </div>
          <h1 className="h1 mb-2">ClaimPulse</h1>
          <p className="label-sm text-brand-dark">Parametric Income Insurance</p>
        </div>

        <div className="card p-6 shadow-xl">
          <div className="flex p-1 bg-brand-blush rounded-lg mb-6 border border-brand-border">
            <button 
              className={`flex-1 py-1.5 text-xs font-bold uppercase tracking-wider rounded-md transition-all ${role === "worker" ? "bg-white text-brand-red shadow-sm border border-brand-border-med" : "text-brand-dark hover:text-brand-red"}`}
              onClick={() => { setRole("worker"); setError(""); }}
            >
              Worker
            </button>
            <button 
              className={`flex-1 py-1.5 text-xs font-bold uppercase tracking-wider rounded-md transition-all ${role === "admin" ? "bg-white text-brand-red shadow-sm border border-brand-border-med" : "text-brand-dark hover:text-brand-red"}`}
              onClick={() => { setRole("admin"); setError(""); }}
            >
              Admin
            </button>
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="label-sm block mb-1.5">
                {role === "worker" ? "Phone Number" : "Username"}
              </label>
              <input 
                type={role === "worker" ? "tel" : "text"}
                className="input"
                placeholder={role === "worker" ? "Enter phone" : "Enter username"}
                value={formData.phone_or_username}
                onChange={e => setFormData({...formData, phone_or_username: e.target.value})}
                required
              />
            </div>
            <div>
              <label className="label-sm block mb-1.5">Password</label>
              <input 
                type="password"
                className="input"
                placeholder="••••••••"
                value={formData.password}
                onChange={e => setFormData({...formData, password: e.target.value})}
                required
              />
            </div>
            
            {error && <p className="text-sm text-brand-red font-medium bg-brand-blush p-2.5 rounded-lg border border-brand-mid">{error}</p>}

            <button type="submit" disabled={loading} className="btn-primary w-full py-3 mt-2 font-bold uppercase tracking-wide">
              {loading ? "Authenticating..." : role === "admin" ? "Access Portal" : "Login"}
            </button>
          </form>
          
          {role === "worker" && (
            <p className="text-center text-sm text-slate-500 mt-6 font-medium">
              Don't have an account? <Link to="/register" className="text-brand-red hover:underline font-bold ml-1">Register</Link>
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
