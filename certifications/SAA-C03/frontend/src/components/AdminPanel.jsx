// AdminPanel.jsx — Panel de administración para gestionar usuarios y solicitudes

import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth, axios } from '../context/AuthContext'

export default function AdminPanel() {
  const navigate = useNavigate()
  const { logout } = useAuth()

  // Estado de los datos
  const [pendingRequests, setPendingRequests] = useState([])
  const [approvedUsers, setApprovedUsers] = useState([])
  const [blockedUsers, setBlockedUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('pending')  // 'pending' | 'users' | 'blocked'

  // Modal de aprobación
  const [approveModal, setApproveModal] = useState(null)  // { id, name, email }
  const [newPassword, setNewPassword] = useState('')
  const [approveLoading, setApproveLoading] = useState(false)
  const [approveError, setApproveError] = useState('')

  // Notificaciones de acción
  const [notification, setNotification] = useState(null)  // { type: 'success'|'error', msg }

  // Cargar datos al montar
  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const [reqRes, usersRes, blockedRes] = await Promise.all([
        axios.get('/admin/requests'),
        axios.get('/admin/users'),
        axios.get('/admin/blocked'),
      ])
      setPendingRequests(reqRes.data)
      setApprovedUsers(usersRes.data)
      setBlockedUsers(blockedRes.data)
    } catch (err) {
      if (err.response?.status === 401) {
        logout()
        navigate('/admin')
      }
    } finally {
      setLoading(false)
    }
  }

  const showNotification = (type, msg) => {
    setNotification({ type, msg })
    setTimeout(() => setNotification(null), 4000)
  }

  // Abrir modal de aprobación
  const openApproveModal = (request) => {
    setApproveModal(request)
    setNewPassword('')
    setApproveError('')
  }

  // Confirmar aprobación de usuario
  const confirmApprove = async () => {
    if (!newPassword || newPassword.length < 6) {
      setApproveError('La contraseña debe tener al menos 6 caracteres.')
      return
    }

    setApproveLoading(true)
    setApproveError('')

    try {
      await axios.post(`/admin/approve/${approveModal.id}`, { password: newPassword })
      showNotification('success', `✅ ${approveModal.name} aprobado. Se envió el correo con sus credenciales.`)
      setApproveModal(null)
      loadData()
    } catch (err) {
      const msg = err.response?.data?.detail || 'Error al aprobar el usuario.'
      setApproveError(msg)
    } finally {
      setApproveLoading(false)
    }
  }

  // Revocar acceso de usuario
  const revokeUser = async (userId, userName) => {
    if (!window.confirm(`¿Revocar el acceso de ${userName}? No podrá iniciar sesión.`)) return

    try {
      await axios.post(`/admin/revoke/${userId}`)
      showNotification('success', `🔒 Acceso de ${userName} revocado.`)
      loadData()
    } catch (err) {
      showNotification('error', err.response?.data?.detail || 'Error al revocar acceso.')
    }
  }

  // Desbloquear usuario (resetea intentos y bloqueo)
  const unblockUser = async (userId, userName) => {
    try {
      await axios.post(`/admin/unblock/${userId}`)
      showNotification('success', `${userName} desbloqueado. Ya puede iniciar sesión.`)
      loadData()
    } catch (err) {
      showNotification('error', err.response?.data?.detail || 'Error al desbloquear.')
    }
  }

  // Mantener bloqueado pero descartar la alerta
  const dismissBlock = async (userId, userName) => {
    try {
      await axios.post(`/admin/dismiss-block/${userId}`)
      showNotification('success', `Alerta de ${userName} descartada.`)
      loadData()
    } catch (err) {
      showNotification('error', err.response?.data?.detail || 'Error al descartar.')
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/admin')
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return 'Nunca'
    return new Date(dateStr).toLocaleString('es-ES', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      hour: '2-digit', minute: '2-digit'
    })
  }

  const activeUsers = approvedUsers.filter(u => u.is_active).length

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Header */}
      <header className="bg-gray-900 border-b border-gray-800 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-orange-500 rounded-lg flex items-center justify-center">
            <svg className="w-5 h-5" viewBox="0 0 100 70" fill="white">
              <ellipse cx="30" cy="45" rx="22" ry="18"/>
              <ellipse cx="52" cy="38" rx="28" ry="22"/>
              <ellipse cx="72" cy="46" rx="18" ry="15"/>
              <rect x="10" y="45" width="80" height="18"/>
            </svg>
          </div>
          <div>
            <h1 className="text-white font-bold">Panel de Administrador</h1>
            <p className="text-gray-400 text-xs">AWS SAA-C03 Study</p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="text-gray-400 hover:text-red-400 text-sm flex items-center gap-1.5 transition-colors"
        >
          🚪 Cerrar sesión
        </button>
      </header>

      <div className="max-w-4xl mx-auto p-6">
        {/* Notificación */}
        {notification && (
          <div className={`mb-4 rounded-xl px-4 py-3 text-sm font-medium ${
            notification.type === 'success'
              ? 'bg-green-900/50 border border-green-700 text-green-300'
              : 'bg-red-900/50 border border-red-700 text-red-300'
          }`}>
            {notification.msg}
          </div>
        )}

        {/* Estadísticas rápidas */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700 text-center">
            <p className="text-3xl font-bold text-orange-400">{pendingRequests.length}</p>
            <p className="text-gray-400 text-sm mt-1">Solicitudes pendientes</p>
          </div>
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700 text-center">
            <p className="text-3xl font-bold text-green-400">{activeUsers}</p>
            <p className="text-gray-400 text-sm mt-1">Usuarios activos</p>
          </div>
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700 text-center">
            <p className={`text-3xl font-bold ${activeUsers >= 5 ? 'text-red-400' : 'text-blue-400'}`}>
              {activeUsers}/5
            </p>
            <p className="text-gray-400 text-sm mt-1">Capacidad</p>
          </div>
          <div
            className="bg-gray-800 rounded-xl p-4 border border-gray-700 text-center cursor-pointer hover:border-yellow-600 transition-colors"
            onClick={() => setActiveTab('blocked')}
          >
            <p className={`text-3xl font-bold ${blockedUsers.length > 0 ? 'text-yellow-400' : 'text-gray-500'}`}>
              {blockedUsers.length}
            </p>
            <p className="text-gray-400 text-sm mt-1">Bloqueados</p>
          </div>
        </div>

        {/* Advertencia de límite */}
        {activeUsers >= 5 && (
          <div className="mb-4 bg-red-900/30 border border-red-700 rounded-xl p-3 text-red-300 text-sm">
            ⚠️ Se ha alcanzado el límite de 5 usuarios activos. Para aprobar nuevas solicitudes,
            primero revoca el acceso de un usuario existente.
          </div>
        )}

        {/* Tabs */}
        <div className="flex gap-2 mb-4">
          <button
            onClick={() => setActiveTab('pending')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 ${
              activeTab === 'pending'
                ? 'bg-orange-500 text-white'
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            Solicitudes pendientes
            {pendingRequests.length > 0 && (
              <span className="bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                {pendingRequests.length}
              </span>
            )}
          </button>
          <button
            onClick={() => setActiveTab('users')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === 'users'
                ? 'bg-orange-500 text-white'
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            Usuarios aprobados
          </button>
          <button
            onClick={() => setActiveTab('blocked')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 ${
              activeTab === 'blocked'
                ? 'bg-yellow-600 text-white'
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            Bloqueados
            {blockedUsers.length > 0 && (
              <span className="bg-yellow-500 text-black text-xs rounded-full w-5 h-5 flex items-center justify-center font-bold">
                {blockedUsers.length}
              </span>
            )}
          </button>
          <button
            onClick={loadData}
            className="ml-auto px-3 py-2 rounded-lg text-sm text-gray-400 hover:text-white bg-gray-800 hover:bg-gray-700 transition-colors"
          >
            🔄 Actualizar
          </button>
        </div>

        {/* Contenido de tabs */}
        {loading ? (
          <div className="text-center py-12">
            <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
            <p className="text-gray-400">Cargando datos...</p>
          </div>
        ) : activeTab === 'pending' ? (
          // ─── Tab: Solicitudes pendientes ────────────────────────────────
          <div>
            {pendingRequests.length === 0 ? (
              <div className="text-center py-12 bg-gray-800 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-4xl mb-3">📭</p>
                <p className="text-gray-400">No hay solicitudes pendientes</p>
              </div>
            ) : (
              <div className="space-y-3">
                {pendingRequests.map(req => (
                  <div
                    key={req.id}
                    className="bg-gray-800 rounded-xl border border-gray-700 p-4 flex items-center justify-between gap-4"
                  >
                    <div className="flex-1 min-w-0">
                      <p className="text-white font-medium">{req.name}</p>
                      <p className="text-gray-400 text-sm">{req.email}</p>
                      <p className="text-gray-600 text-xs mt-0.5">
                        Solicitado el {formatDate(req.created_at)}
                      </p>
                    </div>
                    <button
                      onClick={() => openApproveModal(req)}
                      disabled={activeUsers >= 5}
                      className="bg-green-600 hover:bg-green-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold py-2 px-4 rounded-lg text-sm shrink-0"
                    >
                      Aprobar
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : activeTab === 'users' ? (
          // ─── Tab: Usuarios aprobados ─────────────────────────────────────
          <div>
            {approvedUsers.length === 0 ? (
              <div className="text-center py-12 bg-gray-800 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-4xl mb-3">👥</p>
                <p className="text-gray-400">No hay usuarios aprobados aún</p>
              </div>
            ) : (
              <div className="space-y-3">
                {approvedUsers.map(user => (
                  <div
                    key={user.id}
                    className={`bg-gray-800 rounded-xl border p-4 flex items-center justify-between gap-4 ${
                      user.is_active ? 'border-gray-700' : 'border-gray-700 opacity-50'
                    }`}
                  >
                    <div className="flex items-center gap-3 flex-1 min-w-0">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-bold shrink-0 ${
                        user.is_active ? 'bg-blue-600' : 'bg-gray-600'
                      }`}>
                        {user.name?.charAt(0)?.toUpperCase()}
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <p className="text-white font-medium truncate">{user.name}</p>
                          {!user.is_active && (
                            <span className="bg-red-900/60 text-red-400 text-xs px-2 py-0.5 rounded-full shrink-0">
                              Revocado
                            </span>
                          )}
                        </div>
                        <p className="text-gray-400 text-sm truncate">{user.email}</p>
                        <div className="text-gray-600 text-xs mt-0.5 flex gap-3">
                          <span>Aprobado: {formatDate(user.created_at)}</span>
                          <span>Último acceso: {formatDate(user.last_login)}</span>
                        </div>
                      </div>
                    </div>
                    {user.is_active && (
                      <button
                        onClick={() => revokeUser(user.id, user.name)}
                        className="bg-red-900/50 hover:bg-red-900/80 border border-red-700 text-red-400 hover:text-red-300 font-medium py-1.5 px-3 rounded-lg text-xs shrink-0"
                      >
                        Revocar
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : activeTab === 'blocked' ? (
          // ─── Tab: Usuarios bloqueados ────────────────────────────────────
          <div>
            {blockedUsers.length === 0 ? (
              <div className="text-center py-12 bg-gray-800 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-4xl mb-3">🔓</p>
                <p className="text-gray-400">No hay usuarios bloqueados</p>
              </div>
            ) : (
              <div className="space-y-3">
                <p className="text-gray-400 text-sm mb-2">
                  Estos usuarios alcanzaron el límite de 3 intentos fallidos. Puedes desbloquearlos o descartar la alerta.
                </p>
                {blockedUsers.map(user => (
                  <div
                    key={user.id}
                    className="bg-gray-800 rounded-xl border border-yellow-700/50 p-4 flex items-center justify-between gap-4"
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <p className="text-white font-medium">{user.name}</p>
                        {user.is_still_blocked ? (
                          <span className="bg-red-900/60 text-red-400 text-xs px-2 py-0.5 rounded-full">
                            Bloqueado
                          </span>
                        ) : (
                          <span className="bg-yellow-900/60 text-yellow-400 text-xs px-2 py-0.5 rounded-full">
                            Bloqueo expirado
                          </span>
                        )}
                      </div>
                      <p className="text-gray-400 text-sm">{user.email}</p>
                      <p className="text-gray-500 text-xs mt-0.5">
                        {user.failed_attempts} intento(s) fallido(s)
                        {user.blocked_until && (
                          <> · Bloqueado hasta: {formatDate(user.blocked_until)}</>
                        )}
                      </p>
                    </div>
                    <div className="flex gap-2 shrink-0">
                      <button
                        onClick={() => unblockUser(user.id, user.name)}
                        className="bg-green-700 hover:bg-green-600 text-white font-medium py-1.5 px-3 rounded-lg text-xs"
                      >
                        Desbloquear
                      </button>
                      <button
                        onClick={() => dismissBlock(user.id, user.name)}
                        className="bg-gray-700 hover:bg-gray-600 text-gray-300 font-medium py-1.5 px-3 rounded-lg text-xs"
                      >
                        Descartar
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : null}
      </div>

      {/* Modal de aprobación */}
      {approveModal && (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-800 rounded-2xl border border-gray-700 p-6 w-full max-w-md shadow-2xl">
            <h3 className="text-white font-bold text-lg mb-1">Aprobar usuario</h3>
            <p className="text-gray-400 text-sm mb-5">
              Define una contraseña para <strong className="text-white">{approveModal.name}</strong> ({approveModal.email}).
              Se la enviaremos por correo.
            </p>

            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-300 mb-1">
                Contraseña para el usuario
              </label>
              <input
                type="text"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Mínimo 6 caracteres"
                autoFocus
                className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-green-500"
              />
            </div>

            {approveError && (
              <div className="mb-4 bg-red-900/50 border border-red-700 text-red-300 rounded-lg px-3 py-2 text-sm">
                {approveError}
              </div>
            )}

            <div className="flex gap-3">
              <button
                onClick={() => setApproveModal(null)}
                className="flex-1 bg-gray-700 hover:bg-gray-600 text-gray-300 font-medium py-2.5 px-4 rounded-lg text-sm"
              >
                Cancelar
              </button>
              <button
                onClick={confirmApprove}
                disabled={approveLoading}
                className="flex-1 bg-green-600 hover:bg-green-700 disabled:bg-gray-700 text-white font-semibold py-2.5 px-4 rounded-lg text-sm flex items-center justify-center gap-2"
              >
                {approveLoading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    Aprobando...
                  </>
                ) : (
                  '✅ Aprobar y enviar correo'
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
