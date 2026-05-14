// VsGuide.jsx — Guía comparativa visual de servicios AWS

import React, { useState, useEffect } from 'react'
import { axios } from '../context/AuthContext'

// Mapa de colores de Tailwind para las fichas
const colorMap = {
  blue: 'bg-blue-900/40 border-blue-700 text-blue-300',
  green: 'bg-green-900/40 border-green-700 text-green-300',
  yellow: 'bg-yellow-900/40 border-yellow-700 text-yellow-300',
  orange: 'bg-orange-900/40 border-orange-700 text-orange-300',
  red: 'bg-red-900/40 border-red-700 text-red-300',
  purple: 'bg-purple-900/40 border-purple-700 text-purple-300',
  pink: 'bg-pink-900/40 border-pink-700 text-pink-300',
  teal: 'bg-teal-900/40 border-teal-700 text-teal-300',
  gray: 'bg-gray-700/40 border-gray-600 text-gray-300',
  indigo: 'bg-indigo-900/40 border-indigo-700 text-indigo-300',
}

const dotColorMap = {
  blue: 'bg-blue-400',
  green: 'bg-green-400',
  yellow: 'bg-yellow-400',
  orange: 'bg-orange-400',
  red: 'bg-red-400',
  purple: 'bg-purple-400',
  pink: 'bg-pink-400',
  teal: 'bg-teal-400',
  gray: 'bg-gray-400',
  indigo: 'bg-indigo-400',
}

export default function VsGuide() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [expandedId, setExpandedId] = useState(1)  // Primer comparativa abierta por defecto

  useEffect(() => {
    axios.get('/content/vsguide')
      .then(res => setData(res.data))
      .catch(() => setError('No se pudo cargar la guía comparativa.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="p-6 flex items-center justify-center min-h-64">
      <div className="text-center">
        <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p className="text-gray-400">Cargando guía comparativa...</p>
      </div>
    </div>
  )

  if (error) return (
    <div className="p-6">
      <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-xl p-4">{error}</div>
    </div>
  )

  if (!data) return null

  return (
    <div className="p-6 max-w-3xl mx-auto">
      <div className="mb-6">
        <h1 className="text-xl font-bold text-white">⚖️ Guía Comparativa VS</h1>
        <p className="text-gray-400 text-sm mt-1">
          Comparativas de servicios que más se confunden en el examen AWS CCP
        </p>
      </div>

      <div className="space-y-3">
        {data.comparisons.map((comparison) => (
          <div
            key={comparison.id}
            className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden"
          >
            {/* Header clickable */}
            <button
              className="w-full flex items-center justify-between p-4 text-left hover:bg-gray-700 transition-colors"
              onClick={() => setExpandedId(expandedId === comparison.id ? null : comparison.id)}
            >
              <h2 className="text-white font-semibold text-sm">{comparison.title}</h2>
              <span className="text-gray-400 text-lg ml-2">
                {expandedId === comparison.id ? '▲' : '▼'}
              </span>
            </button>

            {/* Contenido expandido */}
            {expandedId === comparison.id && (
              <div className="px-4 pb-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {comparison.items.map((item) => (
                    <div
                      key={item.name}
                      className={`rounded-xl border p-4 ${colorMap[item.color] || colorMap.gray}`}
                    >
                      {/* Nombre del servicio */}
                      <div className="flex items-center gap-2 mb-2">
                        <div className={`w-2 h-2 rounded-full ${dotColorMap[item.color] || dotColorMap.gray}`}></div>
                        <h3 className="font-bold text-sm">{item.name}</h3>
                      </div>

                      {/* Descripción */}
                      <p className="text-gray-300 text-xs mb-2 leading-relaxed">
                        {item.description}
                      </p>

                      {/* Caso de uso */}
                      <div className="bg-black/20 rounded-lg px-2.5 py-1.5">
                        <p className="text-xs opacity-80">
                          <span className="font-semibold">Cuándo usarlo:</span> {item.use_case}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Nota al pie */}
      <div className="mt-6 bg-blue-900/20 border border-blue-800 rounded-xl p-4 text-sm text-blue-300">
        <p className="font-semibold mb-1">💡 Consejo para el examen</p>
        <p className="text-gray-400 text-xs">
          En el examen AWS CCP, presta atención a las palabras clave del enunciado:
          "sin pasar por Internet" → VPC Endpoint · "baja latencia global + UDP" → Global Accelerator ·
          "datos sensibles en S3" → Macie · "llamadas API sospechosas" → GuardDuty ·
          "failover automático BD" → RDS Multi-AZ · "retención 10+ años" → Glacier Deep Archive
        </p>
      </div>
    </div>
  )
}
