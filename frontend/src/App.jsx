import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import Register from "./pages/Register"
import Login from "./pages/Login"
import WorkerDashboard from "./pages/WorkerDashboard"
import AdminDashboard from "./pages/AdminDashboard"
import ClaimsHistory from "./pages/ClaimsHistory"

const ProtectedRoute = ({ children, role }) => {
  const user = JSON.parse(localStorage.getItem("user") || "null")
  if (!user) return <Navigate to="/login" />
  if (role && user.role !== role) return <Navigate to="/login" />
  return children
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard/:workerId" element={
          <ProtectedRoute role="worker"><WorkerDashboard /></ProtectedRoute>
        } />
        <Route path="/claims/:workerId" element={
          <ProtectedRoute role="worker"><ClaimsHistory /></ProtectedRoute>
        } />
        <Route path="/admin" element={
          <ProtectedRoute role="admin"><AdminDashboard /></ProtectedRoute>
        } />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
