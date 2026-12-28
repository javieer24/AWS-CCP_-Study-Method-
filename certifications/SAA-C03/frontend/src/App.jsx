// App.jsx — Enrutamiento principal de la aplicación

import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import useTimeTracking from './hooks/useTimeTracking'

import Login from './components/Login'
import RequestAccess from './components/RequestAccess'
import Dashboard from './components/Dashboard'
import AdminPanel from './components/AdminPanel'

// Spinner de carga mientras el backend despierta (cold start de Render)
function LoadingScreen() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-950 to-gray-900 flex flex-col items-center justify-center">
      <div className="text-center">
        {/* Logo nube AWS */}
        <div className="mb-6">
          <svg className="w-20 h-20 mx-auto" viewBox="0 0 100 70" fill="none" xmlns="http://www.w3.org/2000/svg">
            <ellipse cx="30" cy="45" rx="22" ry="18" fill="#FF9900" opacity="0.9"/>
            <ellipse cx="52" cy="38" rx="28" ry="22" fill="#FF9900"/>
            <ellipse cx="72" cy="46" rx="18" ry="15" fill="#FF9900" opacity="0.9"/>
            <rect x="10" y="45" width="80" height="18" fill="#FF9900" opacity="0.8"/>
          </svg>
        </div>
        <h1 className="text-3xl font-bold text-white mb-2">AWS SAA-C03 Study</h1>
        <p className="text-blue-300 mb-8">Preparación para la certificación Solutions Architect Associate</p>

        {/* Spinner */}
        <div className="flex items-center justify-center gap-3">
          <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin"></div>
          <span className="text-gray-300 text-sm">Iniciando el servidor...</span>
        </div>
        <p className="text-gray-500 text-xs mt-4">
          El servidor puede tardar hasta 30 segundos en arrancar
        </p>
      </div>
    </div>
  )
}

// Pantalla de error si el backend no responde
function BackendError() {
  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center p-4">
      <div className="text-center max-w-md">
        <div className="text-red-400 text-6xl mb-4">⚠️</div>
        <h2 className="text-2xl font-bold text-white mb-3">Servidor no disponible</h2>
        <p className="text-gray-400 mb-6">
          No se pudo conectar con el servidor. Por favor, intenta recargar la página en unos minutos.
        </p>
        <button
          onClick={() => window.location.reload()}
          className="bg-orange-500 hover:bg-orange-600 text-white font-semibold py-2 px-6 rounded-lg"
        >
          Reintentar
        </button>
      </div>
    </div>
  )
}

// Rutas protegidas que requieren autenticación
function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <LoadingScreen />
  if (!user) return <Navigate to="/login" replace />
  return children
}

// Ruta protegida de administrador
function AdminRoute({ children }) {
  const { isAdmin, loading } = useAuth()
  if (loading) return <LoadingScreen />
  if (!isAdmin) return <Navigate to="/admin" replace />
  return children
}

// Componente principal con lógica de enrutamiento
function AppRoutes() {
  const { loading, backendReady, user, isAdmin } = useAuth()

  // Registro de tiempo de estudio por módulo (localStorage, global a toda la app).
  useTimeTracking()

  if (loading) return <LoadingScreen />
  if (!backendReady) return <BackendError />

  return (
    <Routes>
      {/* Ruta raíz — redirige según estado de sesión */}
      <Route
        path="/"
        element={
          user ? <Navigate to="/dashboard" replace /> :
          isAdmin ? <Navigate to="/admin/panel" replace /> :
          <Navigate to="/login" replace />
        }
      />

      {/* Autenticación */}
      <Route path="/login" element={<Login />} />
      <Route path="/solicitar-acceso" element={<RequestAccess />} />

      {/* Contenido principal (requiere JWT) */}
      <Route
        path="/dashboard/*"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />

      {/* Panel de administrador */}
      <Route path="/admin" element={<Login isAdminLogin />} />
      <Route
        path="/admin/panel"
        element={
          <AdminRoute>
            <AdminPanel />
          </AdminRoute>
        }
      />

      {/* Ruta no encontrada */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
