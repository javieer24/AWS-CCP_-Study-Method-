// MemoCards.jsx — Flashcards de repaso rápido (198 tarjetas, filtrables por dominio)

import React, { useState, useEffect } from 'react'
import { axios } from '../context/AuthContext'
import { Icon } from './icons'

const DOMAIN_COLORS = {
  SEC: { border: 'border-red-700', bg: 'bg-red-950', header: 'bg-red-900/60', title: 'text-red-200', dot: 'bg-red-400' },
  RES: { border: 'border-blue-700', bg: 'bg-blue-950', header: 'bg-blue-900/60', title: 'text-blue-200', dot: 'bg-blue-400' },
  PERF: { border: 'border-green-700', bg: 'bg-green-950', header: 'bg-green-900/60', title: 'text-green-200', dot: 'bg-green-400' },
  COST: { border: 'border-purple-700', bg: 'bg-purple-950', header: 'bg-purple-900/60', title: 'text-purple-200', dot: 'bg-purple-400' },
}

const DOMAIN_LABELS = {
  SEC: 'Security',
  RES: 'Resilience',
  PERF: 'Performance',
  COST: 'Cost Optimization',
}

export default function MemoCards({ domain }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [flipped, setFlipped] = useState({})

  useEffect(() => {
    setData(null)
    setLoading(true)
    setFlipped({})
    const endpoint = domain ? `/content/flashcards?domain=${domain}` : '/content/flashcards'
    axios.get(endpoint)
      .then(res => setData(res.data))
      .catch(() => setError('No se pudo cargar las tarjetas.'))
      .finally(() => setLoading(false))
  }, [domain])

  if (loading) return (
    <div className="p-6 flex items-center justify-center min-h-64">
      <div className="text-center">
        <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p className="text-gray-400">Cargando tarjetas...</p>
      </div>
    </div>
  )

  if (error) return (
    <div className="p-6">
      <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-xl p-4">{error}</div>
    </div>
  )

  if (!data) return null

  const toggleFlip = (cardId) => {
    setFlipped(prev => ({ ...prev, [cardId]: !prev[cardId] }))
  }

  const expandAll = () => {
    const all = {}
    data.cards.forEach(c => { all[c.id] = true })
    setFlipped(all)
  }

  const collapseAll = () => setFlipped({})

  return (
    <div className="p-6 max-w-3xl mx-auto">
      {/* Encabezado */}
      <div className="flex items-start justify-between mb-6 gap-4">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Icon.Flashcards size={22} weight="regular" className="text-orange-400" aria-hidden="true" />
            Flashcards{domain ? ` — ${DOMAIN_LABELS[domain] || domain}` : ''}
          </h1>
          <p className="text-gray-400 text-sm mt-1 font-data">
            {data.total} tarjetas de repaso rápido para el examen SAA-C03
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <button
            onClick={expandAll}
            className="text-xs bg-gray-700 hover:bg-gray-600 text-gray-300 py-1.5 px-3 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
          >
            Expandir todo
          </button>
          <button
            onClick={collapseAll}
            className="text-xs bg-gray-700 hover:bg-gray-600 text-gray-300 py-1.5 px-3 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
          >
            Contraer todo
          </button>
        </div>
      </div>

      {/* Grid de tarjetas */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data.cards.map((card) => {
          const colors = DOMAIN_COLORS[card.domain] || DOMAIN_COLORS.SEC
          const isFlipped = flipped[card.id]

          return (
            <div
              key={card.id}
              role="button"
              tabIndex={0}
              aria-pressed={!!isFlipped}
              className={`rounded-xl border ${colors.border} ${colors.bg} overflow-hidden cursor-pointer select-none transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400`}
              onClick={() => toggleFlip(card.id)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault()
                  toggleFlip(card.id)
                }
              }}
            >
              {/* Header de la tarjeta */}
              <div className={`${colors.header} px-4 py-3 flex items-center justify-between`}>
                <div className="flex items-center gap-2 min-w-0">
                  <div className={`w-2 h-2 rounded-full ${colors.dot} shrink-0`}></div>
                  <h3 className={`font-bold text-xs ${colors.title} truncate`}>{card.domain} · {card.module}</h3>
                </div>
                <span className="text-gray-400 text-xs shrink-0">{isFlipped ? '▲' : '▼'}</span>
              </div>

              {/* Contenido de la tarjeta */}
              <div className="p-4">
                <div className="text-gray-300 text-xs leading-relaxed whitespace-pre-line mb-3">
                  {card.question}
                </div>

                {isFlipped ? (
                  <div className="rounded-lg border px-3 py-2 text-xs bg-black/20 border-gray-700 text-gray-200 flex items-start gap-1.5">
                    <Icon.Tip size={14} weight="regular" className="text-orange-400 shrink-0 mt-0.5" aria-hidden="true" />
                    <span><span className="font-bold">Respuesta: </span>{card.answer_en}</span>
                  </div>
                ) : (
                  <div className="text-gray-600 text-xs italic">
                    Clic para ver la respuesta →
                  </div>
                )}
              </div>
            </div>
          )
        })}
      </div>

      {/* Consejo de uso */}
      <div className="mt-6 bg-gray-800 rounded-xl p-4 border border-gray-700">
        <p className="text-gray-400 text-xs flex items-start gap-1.5">
          <Icon.Tip size={14} weight="regular" className="text-orange-400 shrink-0 mt-0.5" aria-hidden="true" />
          <span>
            <span className="text-gray-300 font-semibold">Cómo usar estas tarjetas:</span>{' '}
            Lee la pregunta e intenta responder antes de hacer clic. Repasa primero las tarjetas
            del dominio donde tengas menor puntaje en los simulacros.
          </span>
        </p>
      </div>
    </div>
  )
}
