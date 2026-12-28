// AuthContext.jsx — Contexto global de autenticación

import React, { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'

const AuthContext = createContext(null)

// URL base del backend desde variable de entorno de Vite
// Puerto 8001 (en vez de 8000) para poder correr esta app junto a la de CCP sin colisionar.
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

// Configurar axios para incluir el token en todas las peticiones
axios.defaults.baseURL = API_URL

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isAdmin, setIsAdmin] = useState(false)
  const [loading, setLoading] = useState(true)     // Cargando estado inicial
  const [backendReady, setBackendReady] = useState(false) // Estado del backend (cold start)

  // Al montar el componente, verificar si hay sesión guardada
  useEffect(() => {
    consumeSsoToken()
    checkBackendHealth()
  }, [])

  // SSO entre apps hermanas: si llegamos con ?sso=<jwt> (link desde la otra app),
  // guardamos ese token como propio y limpiamos la URL para no dejarlo visible
  // en la barra de direcciones ni en el historial.
  const consumeSsoToken = () => {
    try {
      const params = new URLSearchParams(window.location.search)
      const ssoToken = params.get('sso')
      if (ssoToken) {
        localStorage.setItem('token', ssoToken)
        localStorage.removeItem('adminToken')
        params.delete('sso')
        const query = params.toString()
        const newUrl = window.location.pathname + (query ? `?${query}` : '') + window.location.hash
        window.history.replaceState({}, '', newUrl)
      }
    } catch {
      // Si algo falla (ej. entorno sin window.history), seguimos sin SSO
    }
  }

  // Verificar que el backend esté disponible (importante para Render cold start)
  const checkBackendHealth = async () => {
    setLoading(true)
    let attempts = 0
    const maxAttempts = 30  // Intentar por hasta 60 segundos

    while (attempts < maxAttempts) {
      try {
        await axios.get('/health', { timeout: 3000 })
        setBackendReady(true)
        break
      } catch {
        attempts++
        if (attempts < maxAttempts) {
          await new Promise(resolve => setTimeout(resolve, 2000))
        }
      }
    }

    if (attempts >= maxAttempts) {
      setBackendReady(false)
      setLoading(false)
      return
    }

    // Backend listo — verificar sesión guardada
    await restoreSession()
    setLoading(false)
  }

  // Restaurar sesión desde localStorage si el token es válido
  const restoreSession = async () => {
    const token = localStorage.getItem('token')
    const adminToken = localStorage.getItem('adminToken')

    if (adminToken) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${adminToken}`
      setIsAdmin(true)
      return
    }

    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
      try {
        const res = await axios.get('/auth/me')
        setUser(res.data)
      } catch {
        // Token expirado o inválido — limpiar sesión
        localStorage.removeItem('token')
        delete axios.defaults.headers.common['Authorization']
      }
    }
  }

  // Login de usuario normal
  const login = async (email, password) => {
    const res = await axios.post('/auth/login', { email, password })
    const { access_token, user: userData } = res.data

    localStorage.setItem('token', access_token)
    axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
    setUser(userData)
    return userData
  }

  // Login de administrador
  const adminLogin = async (password) => {
    const res = await axios.post('/admin/login', { password })
    const { access_token } = res.data

    localStorage.setItem('adminToken', access_token)
    axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
    setIsAdmin(true)
    return true
  }

  // Cerrar sesión
  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('adminToken')
    delete axios.defaults.headers.common['Authorization']
    setUser(null)
    setIsAdmin(false)
  }

  return (
    <AuthContext.Provider value={{
      user,
      isAdmin,
      loading,
      backendReady,
      login,
      adminLogin,
      logout,
      apiUrl: API_URL
    }}>
      {children}
    </AuthContext.Provider>
  )
}

// Hook personalizado para usar el contexto de autenticación
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth debe usarse dentro de un AuthProvider')
  }
  return context
}

export { axios }
