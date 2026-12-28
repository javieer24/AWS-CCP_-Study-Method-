// RequestAccess.jsx — Formulario para solicitar acceso a la plataforma

import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { axios } from '../context/AuthContext'

export default function RequestAccess() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState(null)  // 'success' | 'error' | 'limit'
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setStatus(null)

    try {
      const res = await axios.post('/auth/request-access', { name, email })
      setStatus('success')
      setMessage(res.data.message)
      setName('')
      setEmail('')
    } catch (err) {
      const detail = err.response?.data?.detail || 'Error al enviar la solicitud.'
      const code = err.response?.status

      if (code === 403) {
        setStatus('limit')
        setMessage(detail)
      } else {
        setStatus('error')
        setMessage(detail)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-950 to-gray-900 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Encabezado */}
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
          <p className="text-blue-300 mt-1 text-sm">Solicitar acceso a la plataforma</p>
        </div>

        {/* Tarjeta del formulario */}
        <div className="bg-gray-800 rounded-2xl shadow-2xl p-8 border border-gray-700">
          <h2 className="text-xl font-semibold text-white mb-2">Solicitar acceso</h2>
          <p className="text-gray-400 text-sm mb-6">
            Completa el formulario y el administrador revisará tu solicitud.
            Recibirás un correo cuando sea aprobada.
          </p>

          {/* Mensaje de éxito */}
          {status === 'success' && (
            <div className="bg-green-900/50 border border-green-700 text-green-300 rounded-lg px-4 py-4 mb-6">
              <p className="font-semibold mb-1">✅ Solicitud enviada</p>
              <p className="text-sm">{message}</p>
            </div>
          )}

          {/* Mensaje de límite alcanzado */}
          {status === 'limit' && (
            <div className="bg-yellow-900/50 border border-yellow-700 text-yellow-300 rounded-lg px-4 py-4 mb-6">
              <p className="font-semibold mb-1">⏳ Lista de espera</p>
              <p className="text-sm">{message}</p>
            </div>
          )}

          {/* Mensaje de error */}
          {status === 'error' && (
            <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-lg px-4 py-3 mb-6 text-sm">
              ⚠️ {message}
            </div>
          )}

          {/* Formulario */}
          {status !== 'success' && (
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">
                  Tu nombre completo
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Javier García"
                  required
                  className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-orange-500 placeholder-gray-400"
                />
              </div>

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
                  className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-orange-500 placeholder-gray-400"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-orange-500 hover:bg-orange-600 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    Enviando...
                  </>
                ) : (
                  'Enviar solicitud'
                )}
              </button>
            </form>
          )}

          <div className="mt-6 text-center">
            <Link to="/login" className="text-gray-400 hover:text-gray-300 text-sm">
              ← Volver al inicio de sesión
            </Link>
          </div>
        </div>

        {/* Información sobre el proceso */}
        <div className="mt-6 bg-gray-800/50 rounded-xl p-4 border border-gray-700">
          <h3 className="text-gray-300 font-medium text-sm mb-2">¿Cómo funciona?</h3>
          <ol className="text-gray-400 text-xs space-y-1">
            <li>1. Envías tu solicitud con nombre y correo</li>
            <li>2. El administrador recibe una notificación</li>
            <li>3. Si aprueba tu solicitud, recibirás un correo con tu contraseña</li>
            <li>4. Entras con tu correo y contraseña</li>
          </ol>
        </div>
      </div>
    </div>
  )
}
