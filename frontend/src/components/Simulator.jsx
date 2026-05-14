// Simulator.jsx — Simulador de escenarios prácticos AWS

import React, { useState, useEffect } from 'react'
import { axios } from '../context/AuthContext'

export default function Simulator() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [currentIndex, setCurrentIndex] = useState(0)
  const [selectedAnswers, setSelectedAnswers] = useState({})
  const [submitted, setSubmitted] = useState({})
  const [score, setScore] = useState(null)
  const [showReview, setShowReview] = useState(false)

  useEffect(() => {
    axios.get('/content/simulator')
      .then(res => setData(res.data))
      .catch(() => setError('No se pudo cargar el simulador.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="p-6 flex items-center justify-center min-h-64">
      <div className="text-center">
        <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p className="text-gray-400">Cargando escenarios...</p>
      </div>
    </div>
  )

  if (error) return (
    <div className="p-6">
      <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-xl p-4">{error}</div>
    </div>
  )

  if (!data) return null

  const scenarios = data.scenarios
  const current = scenarios[currentIndex]
  const total = scenarios.length
  const answeredCount = Object.keys(submitted).length

  const selectOption = (scenarioId, optionId) => {
    if (submitted[scenarioId]) return
    setSelectedAnswers(prev => ({ ...prev, [scenarioId]: [optionId] }))
  }

  const confirmAnswer = () => {
    const sId = current.id
    if (!selectedAnswers[sId]?.length) return
    setSubmitted(prev => ({ ...prev, [sId]: true }))
  }

  const isCorrect = (scenarioId) => {
    const s = scenarios.find(s => s.id === scenarioId)
    const selected = selectedAnswers[scenarioId] || []
    return s.correct.length === selected.length &&
      s.correct.every(c => selected.includes(c))
  }

  const finishSimulator = () => {
    let correctCount = 0
    scenarios.forEach(s => { if (isCorrect(s.id)) correctCount++ })
    setScore(correctCount)
  }

  const restart = () => {
    setCurrentIndex(0)
    setSelectedAnswers({})
    setSubmitted({})
    setScore(null)
    setShowReview(false)
  }

  const getOptionStyle = (scenarioId, optionId, scenario) => {
    const isSelected = (selectedAnswers[scenarioId] || []).includes(optionId)
    const isRevealed = submitted[scenarioId]
    const isCorrectOpt = scenario.correct.includes(optionId)

    if (!isRevealed) {
      return isSelected
        ? 'border-orange-500 bg-orange-900/30 text-white'
        : 'border-gray-600 bg-gray-800 text-gray-300 hover:border-gray-500 hover:bg-gray-700'
    }

    if (isCorrectOpt) return 'border-green-500 bg-green-900/40 text-green-300'
    if (isSelected && !isCorrectOpt) return 'border-red-500 bg-red-900/40 text-red-300'
    return 'border-gray-700 bg-gray-800 text-gray-500'
  }

  // Pantalla de resultado
  if (score !== null && !showReview) {
    const percentage = Math.round((score / total) * 100)
    const passed = percentage >= 70

    return (
      <div className="p-6 max-w-2xl mx-auto">
        <div className="bg-gray-800 rounded-2xl p-8 border border-gray-700 text-center">
          <div className="text-6xl mb-4">{passed ? '🎯' : '📖'}</div>
          <h2 className="text-2xl font-bold text-white mb-2">
            {passed ? '¡Simulación completada!' : 'Revisa los escenarios fallados'}
          </h2>
          <div className={`text-5xl font-bold my-6 ${passed ? 'text-green-400' : 'text-orange-400'}`}>
            {score}/{total}
          </div>
          <p className="text-gray-300 text-lg mb-8">{percentage}% de escenarios resueltos correctamente</p>
          <div className="flex gap-3 justify-center flex-wrap">
            <button
              onClick={() => setShowReview(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-6 rounded-lg"
            >
              Ver revisión
            </button>
            <button
              onClick={restart}
              className="bg-orange-500 hover:bg-orange-600 text-white font-semibold py-2 px-6 rounded-lg"
            >
              Repetir simulador
            </button>
          </div>
        </div>
      </div>
    )
  }

  // Vista de revisión
  if (showReview) {
    return (
      <div className="p-6 max-w-2xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-white">Revisión de escenarios</h2>
          <button onClick={restart} className="text-sm bg-orange-500 hover:bg-orange-600 text-white py-1.5 px-4 rounded-lg">
            Repetir
          </button>
        </div>
        <div className="space-y-4">
          {scenarios.map((s, idx) => {
            const correct = isCorrect(s.id)
            const selected = selectedAnswers[s.id] || []
            return (
              <div key={s.id} className={`rounded-xl p-5 border ${correct ? 'border-green-700 bg-green-900/20' : 'border-red-700 bg-red-900/20'}`}>
                <div className="flex gap-2 mb-3">
                  <span className={`text-lg ${correct ? 'text-green-400' : 'text-red-400'}`}>{correct ? '✓' : '✗'}</span>
                  <p className="text-white text-sm font-medium">E{idx + 1}: {s.scenario}</p>
                </div>
                <div className="space-y-1 mb-3">
                  {s.options.map(opt => {
                    const isRight = s.correct.includes(opt.id)
                    const wasSelected = selected.includes(opt.id)
                    return (
                      <div key={opt.id} className={`text-xs px-3 py-1.5 rounded flex items-center gap-2 ${isRight ? 'bg-green-900/40 text-green-300' : wasSelected ? 'bg-red-900/40 text-red-300' : 'text-gray-500'}`}>
                        <span className="font-bold">{opt.id}.</span>
                        <span>{opt.text}</span>
                        {isRight && <span className="ml-auto">✓ Correcta</span>}
                        {wasSelected && !isRight && <span className="ml-auto">✗ Tu respuesta</span>}
                      </div>
                    )
                  })}
                </div>
                <p className="text-gray-400 text-xs bg-gray-800 rounded-lg p-3">💡 {s.explanation}</p>
              </div>
            )
          })}
        </div>
      </div>
    )
  }

  // Vista principal del simulador
  const sId = current.id
  const isSubmitted = submitted[sId]
  const currentSelected = selectedAnswers[sId] || []

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <div className="mb-6">
        <h1 className="text-xl font-bold text-white">{data.title}</h1>
        <p className="text-gray-400 text-sm mt-1">
          Escenario {currentIndex + 1} de {total} · {answeredCount} respondidos
        </p>
      </div>

      {/* Barra de progreso */}
      <div className="h-2 bg-gray-800 rounded-full mb-6">
        <div
          className="h-2 bg-purple-500 rounded-full transition-all duration-300"
          style={{ width: `${(answeredCount / total) * 100}%` }}
        />
      </div>

      {/* Tarjeta de escenario */}
      <div className="bg-gray-800 rounded-2xl p-6 border border-gray-700 mb-4">
        {/* Badge de escenario */}
        <div className="inline-flex items-center gap-1.5 bg-purple-900/50 border border-purple-700 text-purple-300 text-xs px-3 py-1 rounded-full mb-3">
          🎯 Escenario Práctico
        </div>

        <p className="text-white font-medium text-base mb-4 leading-relaxed">{current.scenario}</p>

        <div className="space-y-2.5">
          {current.options.map(opt => (
            <button
              key={opt.id}
              onClick={() => selectOption(sId, opt.id)}
              disabled={isSubmitted}
              className={`w-full text-left flex items-start gap-3 p-3 rounded-xl border transition-all ${getOptionStyle(sId, opt.id, current)}`}
            >
              <span className="font-bold text-sm min-w-[20px]">{opt.id}.</span>
              <span className="text-sm">{opt.text}</span>
            </button>
          ))}
        </div>

        {isSubmitted && (
          <div className={`mt-4 p-4 rounded-xl border text-sm ${
            isCorrect(sId)
              ? 'bg-green-900/30 border-green-700 text-green-300'
              : 'bg-red-900/30 border-red-700 text-red-300'
          }`}>
            <p className="font-semibold mb-1">{isCorrect(sId) ? '✅ ¡Correcto!' : '❌ Incorrecto'}</p>
            <p className="text-gray-300 text-xs">{current.explanation}</p>
          </div>
        )}
      </div>

      {/* Navegación */}
      <div className="flex justify-between items-center gap-3">
        <button
          onClick={() => setCurrentIndex(i => Math.max(0, i - 1))}
          disabled={currentIndex === 0}
          className="px-4 py-2 text-sm text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
        >
          ← Anterior
        </button>

        <div className="flex gap-2">
          {!isSubmitted ? (
            <button
              onClick={confirmAnswer}
              disabled={!currentSelected.length}
              className="bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold py-2 px-5 rounded-lg text-sm"
            >
              Confirmar
            </button>
          ) : currentIndex < total - 1 ? (
            <button
              onClick={() => setCurrentIndex(i => i + 1)}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-5 rounded-lg text-sm"
            >
              Siguiente →
            </button>
          ) : (
            <button
              onClick={finishSimulator}
              className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-5 rounded-lg text-sm"
            >
              Ver resultado 🎯
            </button>
          )}
        </div>
      </div>

      {/* Navegación numérica */}
      <div className="mt-4 flex flex-wrap gap-1.5 justify-center">
        {scenarios.map((s, idx) => (
          <button
            key={s.id}
            onClick={() => setCurrentIndex(idx)}
            className={`w-7 h-7 text-xs rounded-full font-medium transition-colors ${
              idx === currentIndex ? 'bg-purple-500 text-white' :
              submitted[s.id] ? (isCorrect(s.id) ? 'bg-green-700 text-green-200' : 'bg-red-700 text-red-200') :
              'bg-gray-700 text-gray-400 hover:bg-gray-600'
            }`}
          >
            {idx + 1}
          </button>
        ))}
      </div>
    </div>
  )
}
