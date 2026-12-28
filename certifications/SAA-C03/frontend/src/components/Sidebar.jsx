// Sidebar.jsx — Barra lateral de navegación del dashboard

import React from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Icon } from './icons'

// Ítems de navegación agrupados en dos secciones colapsables. Las rutas y
// componentes son exactamente los mismos de antes — esto es solo una
// reorganización visual del sidebar, no un cambio de enrutamiento.
const teoricaItems = [
  { path: '/dashboard', label: 'Inicio', icon: Icon.Home, end: true },
  { path: '/dashboard/simulacro', label: 'Simulacro (65 preg.)', icon: Icon.Simulacro },
  { path: '/dashboard/dominio/SEC', label: 'Security (30%)', icon: Icon.Security },
  { path: '/dashboard/dominio/RES', label: 'Resilience (26%)', icon: Icon.Resilience },
  { path: '/dashboard/dominio/PERF', label: 'Performance (24%)', icon: Icon.Performance },
  { path: '/dashboard/dominio/COST', label: 'Cost Optimization (20%)', icon: Icon.Cost },
  { path: '/dashboard/flashcards', label: 'Flashcards', icon: Icon.Flashcards },
  { path: '/dashboard/plan', label: 'Plan Zero to Hero', icon: Icon.Plan },
]

const labsItems = [
  { path: '/dashboard/labs', label: 'Labs Floci (en vivo)', icon: Icon.Labs },
]

export default function Sidebar({ isOpen, onClose }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  // SSO: pasa el token actual como ?sso= a la app hermana (CCP) para entrar
  // ya logueado, sin pedir credenciales de nuevo. Puerto fijo según certs.config.json.
  const handleSwitchCert = () => {
    const token = localStorage.getItem('token')
    const targetUrl = 'http://localhost:5173'
    window.location.href = token ? `${targetUrl}/?sso=${encodeURIComponent(token)}` : targetUrl
  }

  // Volver al portal (selector de certificaciones). Navegación simple, sin SSO:
  // el portal tiene su propio login/sesión independiente.
  const handleGoToPortal = () => {
    window.location.href = 'http://localhost:3000'
  }

  const linkClasses = ({ isActive }) =>
    `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900 ${
      isActive
        ? 'bg-orange-500 text-white'
        : 'text-gray-300 hover:bg-gray-700 hover:text-white'
    }`

  return (
    <>
      {/* Overlay para móvil */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-20 lg:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside className={`
        fixed lg:static inset-y-0 left-0 z-30
        w-64 bg-gray-900 border-r border-gray-800
        flex flex-col h-full
        transform transition-transform duration-300
        ${isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
      `}>
        {/* Logo */}
        <div className="p-6 border-b border-gray-800">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-orange-500 rounded-lg flex items-center justify-center">
              <svg className="w-6 h-6" viewBox="0 0 100 70" fill="white">
                <ellipse cx="30" cy="45" rx="22" ry="18"/>
                <ellipse cx="52" cy="38" rx="28" ry="22"/>
                <ellipse cx="72" cy="46" rx="18" ry="15"/>
                <rect x="10" y="45" width="80" height="18"/>
              </svg>
            </div>
            <div>
              <p className="text-white font-bold text-sm">AWS SAA-C03 Study</p>
              <p className="text-gray-400 text-xs">Solutions Architect Associate</p>
            </div>
          </div>
        </div>

        {/* Navegación */}
        <nav className="flex-1 p-4 space-y-3 overflow-y-auto">
          <details className="group" open>
            <summary className="flex items-center justify-between px-2 py-1.5 text-xs font-semibold uppercase tracking-wide text-gray-500 cursor-pointer select-none hover:text-gray-300">
              <span>📖 Teórica</span>
              <span className="transition-transform duration-200 group-open:rotate-180" aria-hidden="true">▾</span>
            </summary>
            <div className="mt-1 space-y-1">
              {teoricaItems.map((item) => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.end}
                  className={linkClasses}
                  onClick={onClose}
                >
                  <item.icon size={20} weight="regular" className="shrink-0" aria-hidden="true" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </div>
          </details>

          <details className="group" open>
            <summary className="flex items-center justify-between px-2 py-1.5 text-xs font-semibold uppercase tracking-wide text-gray-500 cursor-pointer select-none hover:text-gray-300">
              <span>🧪 Labs</span>
              <span className="transition-transform duration-200 group-open:rotate-180" aria-hidden="true">▾</span>
            </summary>
            <div className="mt-1 space-y-1">
              {labsItems.map((item) => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.end}
                  className={linkClasses}
                  onClick={onClose}
                >
                  <item.icon size={20} weight="regular" className="shrink-0" aria-hidden="true" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </div>
          </details>
        </nav>

        {/* Volver al portal (todas las certificaciones) */}
        <div className="px-4 pt-2">
          <button
            onClick={handleGoToPortal}
            className="w-full flex items-center gap-2 px-3 py-2 text-orange-300 hover:text-white hover:bg-orange-900/40 border border-orange-800 rounded-lg text-sm font-medium cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900"
          >
            <Icon.Home size={18} weight="regular" aria-hidden="true" />
            <span>Inicio (todas las certificaciones)</span>
          </button>
        </div>

        {/* Cambiar de certificación (SSO) */}
        <div className="px-4 pt-2 pb-2">
          <button
            onClick={handleSwitchCert}
            className="w-full flex items-center gap-2 px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 border border-gray-700 rounded-lg text-sm cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900"
          >
            <Icon.SwitchCert size={18} weight="regular" aria-hidden="true" />
            <span>Cambiar certificación (CCP)</span>
          </button>
        </div>

        {/* Información del usuario y logout */}
        <div className="p-4 border-t border-gray-800">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white text-sm font-bold">
              {user?.name?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-white text-sm font-medium truncate">{user?.name}</p>
              <p className="text-gray-400 text-xs truncate">{user?.email}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-3 py-2 text-gray-400 hover:text-red-400 hover:bg-gray-800 rounded-lg text-sm cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900"
          >
            <Icon.Logout size={18} weight="regular" aria-hidden="true" />
            <span>Cerrar sesión</span>
          </button>
        </div>
      </aside>
    </>
  )
}
