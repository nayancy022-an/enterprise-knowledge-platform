
import {
  Brain,
  LayoutDashboard,
  Files,
  MessageSquare,
  LogOut,
} from 'lucide-react'
import { useAuth } from '../context/useAuth'

import { NavLink, useNavigate } from 'react-router-dom'


function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="sidebar-logo">
          <Brain size={24} />
        </div>
        <div>
          <h2>EKIP</h2>
          <span>Knowledge Platform</span>
        </div>
      </div>

      <div className="sidebar-section">
        <p className="sidebar-label">WORKSPACE</p>

        <NavLink to="/dashboard" className="sidebar-link">
          <LayoutDashboard size={19} />
          <span>Dashboard</span>
        </NavLink>

        <NavLink to="/dashboard" className="sidebar-link">
          <Files size={19} />
          <span>My Documents</span>
        </NavLink>

        <NavLink to="/dashboard" className="sidebar-link">
          <MessageSquare size={19} />
          <span>AI Assistant</span>
        </NavLink>
      </div>

      <div className="sidebar-bottom">
        <div className="sidebar-user">
          <div className="user-avatar">
            {user?.email?.charAt(0).toUpperCase() || 'U'}
          </div>

          <div className="user-details">
            <strong>{user?.email || 'User'}</strong>
            <span>Workspace member</span>
          </div>
        </div>

        <button className="logout-button" onClick={handleLogout}>
          <LogOut size={18} />
          <span>Sign out</span>
        </button>
      </div>
    </aside>
  )
}

export default Navbar
