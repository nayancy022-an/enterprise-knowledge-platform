
import { Navigate, Outlet } from 'react-router-dom'

import { useAuth } from '../context/useAuth'

function ProtectedRoute() {
  const { isAuthenticated, loading } = useAuth()

  if (loading) {
    return (
      <div className="auth-loading">
        Checking authentication...
      </div>
    )
  }

  return isAuthenticated
    ? <Outlet />
    : <Navigate to="/login" replace />
}

export default ProtectedRoute
