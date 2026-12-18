
import { useEffect, useState } from 'react'
import AuthContext from './AuthContext'
import api from '../api/axios'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)

  const [loading, setLoading] = useState(
    () => Boolean(localStorage.getItem('ekip_token'))
  )

  useEffect(() => {
    const token = localStorage.getItem('ekip_token')

    if (!token) return

    api.get('/auth/me')
      .then((response) => {
        setUser(response.data)
      })
      .catch(() => {
        localStorage.removeItem('ekip_token')
        setUser(null)
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  const login = async (email, password) => {
    const response = await api.post('/auth/login', {
      email,
      password,
    })

    localStorage.setItem('ekip_token', response.data.access_token)

    const profile = await api.get('/auth/me')
    setUser(profile.data)

    return profile.data
  }

  const register = async (email, password) => {
    const response = await api.post('/auth/register', {
      email,
      password,
    })

    return response.data
  }

  const logout = () => {
    localStorage.removeItem('ekip_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        logout,
        isAuthenticated: Boolean(user),
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
