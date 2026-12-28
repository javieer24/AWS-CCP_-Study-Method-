// useTimeTracking.js — Registro de tiempo de estudio por módulo/sección.
// localStorage sigue siendo el cache/fallback instantáneo para la UI (sin
// esperar red, funciona offline), pero cada flush también intenta persistir
// el delta en el backend (/study-time) para que sea visible cross-origin
// (ej. el portal en localhost:3000) y no se pierda al cambiar de navegador.
// Si el POST falla, no rompe nada: localStorage ya quedó actualizado.

import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router-dom'

export const STORAGE_KEY = 'saa_c03_time_tracking'

// Misma URL base que usa AuthContext (VITE_API_URL o el puerto 8001 por defecto).
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

// Envía el delta al backend sin bloquear la navegación. El endpoint /study-time
// requiere el header Authorization (Bearer), que sendBeacon no soporta, así
// que se usa fetch con keepalive:true en todos los casos — eso incluye
// beforeunload, donde keepalive permite que la petición sobreviva al cierre
// de la página (a diferencia de un fetch normal, que se cancelaría).
function flushToBackend(label, seconds) {
  if (!label || !seconds || seconds <= 0) return
  let token = null
  try {
    token = localStorage.getItem('token')
  } catch {
    return // sin storage no hay forma de leer el token; se omite el POST
  }
  if (!token) return // sin sesión no hay a quién atribuirle el tiempo

  try {
    fetch(`${API_URL}/study-time`, {
      method: 'POST',
      keepalive: true,
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ module_label: label, delta_seconds: seconds })
    }).catch(() => {
      // best-effort: si falla (red, backend caído, token expirado), no pasa
      // nada — localStorage ya tiene el dato y se reintentará en el próximo flush.
    })
  } catch {
    // fetch pudo no estar disponible en algún entorno raro; se ignora.
  }
}

// Mapeo ruta -> etiqueta legible. Debe ir de más específica a menos
// específica, porque se usa pathname.startsWith(prefix) y la primera
// coincidencia gana. Las etiquetas reflejan lo que muestra Sidebar.jsx.
const ROUTE_LABELS = [
  { prefix: '/dashboard/dominio/SEC', label: 'Security (30%)' },
  { prefix: '/dashboard/dominio/RES', label: 'Resilience (26%)' },
  { prefix: '/dashboard/dominio/PERF', label: 'Performance (24%)' },
  { prefix: '/dashboard/dominio/COST', label: 'Cost Optimization (20%)' },
  { prefix: '/dashboard/simulacro', label: 'Simulacro' },
  { prefix: '/dashboard/flashcards', label: 'Flashcards' },
  { prefix: '/dashboard/plan', label: 'Plan Zero to Hero' },
  { prefix: '/dashboard/labs', label: 'Labs Floci' },
  { prefix: '/dashboard/banco', label: 'Banco de Preguntas' },
  { prefix: '/dashboard', label: 'Inicio' },
]

function getLabelForPath(pathname) {
  const match = ROUTE_LABELS.find((r) => pathname.startsWith(r.prefix))
  return match ? match.label : null
}

function flushToStorage(label, seconds) {
  if (!label || !seconds || seconds <= 0) return
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const data = raw ? JSON.parse(raw) : {}
    data[label] = (data[label] || 0) + seconds
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
  } catch {
    // localStorage no disponible (modo privado) o JSON corrupto: se ignora.
  }
}

// Hook global: se monta una sola vez (ver App.jsx) y observa los cambios
// de ruta para acumular tiempo por módulo en localStorage.
export default function useTimeTracking() {
  const location = useLocation()
  const segmentRef = useRef({ label: null, startTs: null })

  const flushCurrentSegment = () => {
    const { label, startTs } = segmentRef.current
    if (!label || !startTs) return
    const elapsedSeconds = Math.round((Date.now() - startTs) / 1000)
    flushToStorage(label, elapsedSeconds)
    flushToBackend(label, elapsedSeconds)
    // Reinicia el punto de partida: evita doble conteo si otro disparador
    // (visibilitychange, beforeunload, cambio de ruta) vuelve a hacer flush.
    segmentRef.current.startTs = Date.now()
  }

  // Cambio de ruta: cierra el segmento anterior (cleanup) y abre uno nuevo (body).
  useEffect(() => {
    const label = getLabelForPath(location.pathname)
    segmentRef.current = { label, startTs: Date.now() }

    return () => {
      flushCurrentSegment()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [location.pathname])

  // Pestaña oculta o cierre/recarga: volcar lo acumulado para no perder tiempo.
  useEffect(() => {
    const handleVisibility = () => {
      if (document.visibilityState === 'hidden') {
        flushCurrentSegment()
      } else {
        // Al volver a estar visible no se cuenta el tiempo que estuvo oculta.
        segmentRef.current.startTs = Date.now()
      }
    }
    const handleBeforeUnload = () => {
      flushCurrentSegment()
    }

    document.addEventListener('visibilitychange', handleVisibility)
    window.addEventListener('beforeunload', handleBeforeUnload)

    return () => {
      document.removeEventListener('visibilitychange', handleVisibility)
      window.removeEventListener('beforeunload', handleBeforeUnload)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
}

// Lee el objeto { [label]: segundos } almacenado. Siempre devuelve un objeto.
export function readTimeTrackingData() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? JSON.parse(raw) : {}
  } catch {
    return {}
  }
}

export function clearTimeTrackingData() {
  try {
    localStorage.removeItem(STORAGE_KEY)
  } catch {
    // ignorar
  }
}

// Formatea segundos como "Xh Ym" (o "Ym" si no llega a una hora, "0m" si es 0).
export function formatDuration(totalSeconds) {
  const minutes = Math.round(totalSeconds / 60)
  const hours = Math.floor(minutes / 60)
  const remMinutes = minutes % 60
  if (hours <= 0) return `${remMinutes}m`
  return `${hours}h ${remMinutes}m`
}
