// MemoCards.jsx — Tarjetas mnemotécnicas para recordar conceptos clave

import React, { useState, useEffect } from 'react'
import { axios } from '../context/AuthContext'

const cardColorMap = {
  blue: {
    bg: 'bg-blue-950',
    border: 'border-blue-700',
    header: 'bg-blue-900/60',
    title: 'text-blue-200',
    mnemonic: 'bg-blue-900/40 border-blue-700 text-blue-300',
    dot: 'bg-blue-400'
  },
  green: {
    bg: 'bg-green-950',
    border: 'border-green-700',
    header: 'bg-green-900/60',
    title: 'text-green-200',
    mnemonic: 'bg-green-900/40 border-green-700 text-green-300',
    dot: 'bg-green-400'
  },
  purple: {
    bg: 'bg-purple-950',
    border: 'border-purple-700',
    header: 'bg-purple-900/60',
    title: 'text-purple-200',
    mnemonic: 'bg-purple-900/40 border-purple-700 text-purple-300',
    dot: 'bg-purple-400'
  },
  red: {
    bg: 'bg-red-950',
    border: 'border-red-700',
    header: 'bg-red-900/60',
    title: 'text-red-200',
    mnemonic: 'bg-red-900/40 border-red-700 text-red-300',
    dot: 'bg-red-400'
  },
  teal: {
    bg: 'bg-teal-950',
    border: 'border-teal-700',
    header: 'bg-teal-900/60',
    title: 'text-teal-200',
    mnemonic: 'bg-teal-900/40 border-teal-700 text-teal-300',
    dot: 'bg-teal-400'
  },
  yellow: {
    bg: 'bg-yellow-950',
    border: 'border-yellow-700',
    header: 'bg-yellow-900/60',
    title: 'text-yellow-200',
    mnemonic: 'bg-yellow-900/40 border-yellow-700 text-yellow-300',
    dot: 'bg-yellow-400'
  },
  orange: {
    bg: 'bg-orange-950',
    border: 'border-orange-700',
    header: 'bg-orange-900/60',
    title: 'text-orange-200',
    mnemonic: 'bg-orange-900/40 border-orange-700 text-orange-300',
    dot: 'bg-orange-400'
  },
  indigo: {
    bg: 'bg-indigo-950',
    border: 'border-indigo-700',
    header: 'bg-indigo-900/60',
    title: 'text-indigo-200',
    mnemonic: 'bg-indigo-900/40 border-indigo-700 text-indigo-300',
    dot: 'bg-indigo-400'
  },
}

export default function MemoCards() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [flipped, setFlipped] = useState({})  // { cardId: true } = voltear para ver la regla

  useEffect(() => {
    axios.get('/content/memocards')
      .then(res => setData(res.data))
      .catch(() => setError('No se pudo cargar las tarjetas.'))
      .finally(() => setLoading(false))
  }, [])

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
          <h1 className="text-xl font-bold text-white">🧠 Memo Cards</h1>
          <p className="text-gray-400 text-sm mt-1">
            Reglas mnemotécnicas para los conceptos clave del examen
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <button
            onClick={expandAll}
            className="text-xs bg-gray-700 hover:bg-gray-600 text-gray-300 py-1.5 px-3 rounded-lg"
          >
            Expandir todo
          </button>
          <button
            onClick={collapseAll}
            className="text-xs bg-gray-700 hover:bg-gray-600 text-gray-300 py-1.5 px-3 rounded-lg"
          >
            Contraer todo
          </button>
        </div>
      </div>

      {/* Grid de tarjetas */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data.cards.map((card) => {
          const colors = cardColorMap[card.color] || cardColorMap.blue
          const isFlipped = flipped[card.id]

          return (
            <div
              key={card.id}
              className={`rounded-xl border ${colors.border} ${colors.bg} overflow-hidden cursor-pointer select-none`}
              onClick={() => toggleFlip(card.id)}
            >
              {/* Header de la tarjeta */}
              <div className={`${colors.header} px-4 py-3 flex items-center justify-between`}>
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${colors.dot}`}></div>
                  <h3 className={`font-bold text-sm ${colors.title}`}>{card.title}</h3>
                </div>
                <span className="text-gray-400 text-xs">{isFlipped ? '▲' : '▼'}</span>
              </div>

              {/* Contenido de la tarjeta */}
              <div className="p-4">
                {/* Contenido principal — siempre visible */}
                <div className="text-gray-300 text-xs leading-relaxed whitespace-pre-line mb-3">
                  {card.content}
                </div>

                {/* Regla mnemotécnica — se muestra al expandir */}
                {isFlipped && (
                  <div className={`rounded-lg border px-3 py-2 text-xs ${colors.mnemonic}`}>
                    <span className="font-bold">🔑 Regla: </span>
                    {card.mnemonic}
                  </div>
                )}

                {!isFlipped && (
                  <div className="text-gray-600 text-xs italic">
                    Clic para ver la regla mnemotécnica →
                  </div>
                )}
              </div>
            </div>
          )
        })}
      </div>

      {/* Consejo de uso */}
      <div className="mt-6 bg-gray-800 rounded-xl p-4 border border-gray-700">
        <p className="text-gray-400 text-xs">
          <span className="text-gray-300 font-semibold">💡 Cómo usar estas tarjetas:</span>{' '}
          Lee el contenido de cada tarjeta e intenta recordar la regla antes de hacer clic.
          Repasa las tarjetas de colores que más se te confunden. El examen CCP tiene muchas preguntas
          de "¿cuándo usar X vs Y?" — estas reglas te ayudarán a distinguirlos rápido.
        </p>
      </div>
    </div>
  )
}
