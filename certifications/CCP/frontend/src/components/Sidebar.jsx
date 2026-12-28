// Sidebar.jsx — Barra lateral de navegación del dashboard

import React, { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const navItems = [
  { path: '/dashboard', label: 'Inicio', icon: '🏠', end: true },
  { path: '/dashboard/quiz1', label: 'Quiz 1 — T1 a T7', icon: '🔐' },
  { path: '/dashboard/quiz2', label: 'Quiz 2 — T8 a T13', icon: '💡' },
  { path: '/dashboard/simulador', label: 'Simulador', icon: '🎯' },
  { path: '/dashboard/comparativas', label: 'Guia VS', icon: '⚖️' },
  { path: '/dashboard/memocards', label: 'Memo Cards', icon: '🧠' },
  { path: '/dashboard/plan', label: 'Plan Zero to Hero', icon: '📅' },
]

export default function Sidebar({ isOpen, onClose }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  // SSO: pasa el token actual como ?sso= a la app hermana (SAA-C03) para entrar
  // ya logueado, sin pedir credenciales de nuevo. Puerto fijo según certs.config.json.
  const handleSwitchCert = () => {
    const token = localStorage.getItem('token')
    const targetUrl = 'http://localhost:5174'
    window.location.href = token ? `${targetUrl}/?sso=${encodeURIComponent(token)}` : targetUrl
  }

  const linkClasses = ({ isActive }) =>
    `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-colors ${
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
              <p className="text-white font-bold text-sm">AWS CCP Study</p>
              <p className="text-gray-400 text-xs">Cloud Practitioner</p>
            </div>
          </div>
        </div>

        {/* Navegación */}
        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.end}
              className={linkClasses}
              onClick={onClose}
            >
              <span className="text-lg">{item.icon}</span>
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        {/* Cambiar de certificación (SSO) */}
        <div className="px-4 pb-2">
          <button
            onClick={handleSwitchCert}
            className="w-full flex items-center gap-2 px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 border border-gray-700 rounded-lg text-sm transition-colors"
          >
            <span>⇄</span>
            <span>Cambiar certificación (SAA-C03)</span>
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
            className="w-full flex items-center gap-2 px-3 py-2 text-gray-400 hover:text-red-400 hover:bg-gray-800 rounded-lg text-sm transition-colors"
          >
            <span>🚪</span>
            <span>Cerrar sesión</span>
          </button>
        </div>
      </aside>
    </>
  )
}
