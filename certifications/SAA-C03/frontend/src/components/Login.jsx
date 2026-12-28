// Login.jsx — Pantalla de inicio de sesión (usuarios y administrador)

import React, { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Login({ isAdminLogin = false }) {
  const navigate = useNavigate()
  const { login, adminLogin } = useAuth()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (isAdminLogin) {
        // Login de administrador — solo necesita contraseña
        await adminLogin(password)
        navigate('/admin/panel')
      } else {
        // Login de usuario normal
        await login(email, password)
        navigate('/dashboard')
      }
    } catch (err) {
      const msg = err.response?.data?.detail || 'Error al iniciar sesión. Intenta de nuevo.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-950 to-gray-900 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo y título */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-orange-500 rounded-2xl mb-4 shadow-lg">
            <svg className="w-10 h-10" viewBox="0 0 100 70" fill="white" xmlns="http://www.w3.org/2000/svg">
              <ellipse cx="30" cy="45" rx="22" ry="18"/>
              <ellipse cx="52" cy="38" rx="28" ry="22"/>
              <ellipse cx="72" cy="46" rx="18" ry="15"/>
              <rect x="10" y="45" width="80" height="18"/>
            </svg>
          </div>
          <h1 className="text-3xl font-bold text-white">AWS SAA-C03 Study</h1>
          <p className="text-blue-300 mt-1 text-sm">
            {isAdminLogin ? 'Panel de Administrador' : 'Plataforma de Estudio'}
          </p>
        </div>

        {/* Tarjeta del formulario */}
        <div className="bg-gray-800 rounded-2xl shadow-2xl p-8 border border-gray-700">
          <h2 className="text-xl font-semibold text-white mb-6">
            {isAdminLogin ? '🔐 Acceso Administrador' : 'Iniciar Sesión'}
          </h2>

          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Campo email — solo para usuarios normales */}
            {!isAdminLogin && (
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">
                  Correo electrónico
                </label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="tu@correo.com"
                  required
                  className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent placeholder-gray-400"
                />
              </div>
            )}

            {/* Campo contraseña */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">
                {isAdminLogin ? 'Contraseña de administrador' : 'Contraseña'}
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                required
                className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent placeholder-gray-400"
              />
            </div>

            {/* Mensaje de error */}
            {error && (
              <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-lg px-4 py-3 text-sm">
                ⚠️ {error}
              </div>
            )}

            {/* Botón de submit */}
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-orange-500 hover:bg-orange-600 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  Verificando...
                </>
              ) : (
                isAdminLogin ? 'Entrar al panel' : 'Iniciar sesión'
              )}
            </button>
          </form>

          {/* Link para solicitar acceso — solo usuarios normales */}
          {!isAdminLogin && (
            <div className="mt-6 text-center">
              <p className="text-gray-400 text-sm">
                ¿No tienes acceso aún?{' '}
                <Link
                  to="/solicitar-acceso"
                  className="text-orange-400 hover:text-orange-300 font-medium"
                >
                  Solicitar acceso
                </Link>
              </p>
            </div>
          )}

          {/* Link para volver al login de usuarios */}
          {isAdminLogin && (
            <div className="mt-6 text-center">
              <Link to="/login" className="text-gray-400 hover:text-gray-300 text-sm">
                ← Volver al login de usuarios
              </Link>
            </div>
          )}
        </div>

        <p className="text-center text-gray-600 text-xs mt-6">
          AWS Solutions Architect Associate Certification Prep
        </p>
      </div>
    </div>
  )
}
