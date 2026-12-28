// Quiz.jsx — Componente de cuestionario interactivo genérico (dominios, banco completo, simulacro)

import React, { useState, useEffect } from 'react'
import { axios } from '../context/AuthContext'
import { Icon } from './icons'
import ServiceGraph from './ServiceGraph'

// Mapa estatico para que Tailwind detecte las clases en build (evita clases dinamicas)
const PROGRESS_BAR_COLORS = {
  orange: 'bg-orange-500',
  blue: 'bg-blue-500',
  green: 'bg-green-500',
  purple: 'bg-purple-500',
  red: 'bg-red-500',
}

export default function Quiz({ endpoint, title: fallbackTitle, accentColor = 'orange' }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Estado del quiz
  const [currentIndex, setCurrentIndex] = useState(0)
  const [selectedAnswers, setSelectedAnswers] = useState({}) // { questionId: ['A', 'B'] }
  const [submitted, setSubmitted] = useState({})             // { questionId: true }
  const [score, setScore] = useState(null)                   // null = en progreso
  const [showReview, setShowReview] = useState(false)

  // Cargar preguntas al montar o cambiar de endpoint
  useEffect(() => {
    setData(null)
    setLoading(true)
    setError('')
    setCurrentIndex(0)
    setSelectedAnswers({})
    setSubmitted({})
    setScore(null)
    setShowReview(false)

    axios.get(endpoint)
      .then(res => setData(res.data))
      .catch(() => setError('No se pudo cargar el cuestionario.'))
      .finally(() => setLoading(false))
  }, [endpoint])

  if (loading) return (
    <div className="p-6 flex items-center justify-center min-h-64">
      <div className="text-center">
        <div className="w-8 h-8 border-4 border-orange-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p className="text-gray-400">Cargando preguntas...</p>
      </div>
    </div>
  )

  if (error) return (
    <div className="p-6">
      <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-xl p-4">{error}</div>
    </div>
  )

  if (!data) return null

  const questions = data.questions
  if (!questions || questions.length === 0) return (
    <div className="p-6">
      <div className="bg-gray-800 border border-gray-700 text-gray-400 rounded-xl p-6 text-center">
        No hay preguntas disponibles para este filtro.
      </div>
    </div>
  )

  const current = questions[currentIndex]
  const totalQuestions = questions.length
  const answeredCount = Object.keys(submitted).length

  // Seleccionar/deseleccionar una opción
  const toggleOption = (questionId, optionId, isMultiple) => {
    if (submitted[questionId]) return  // Ya respondió esta pregunta

    setSelectedAnswers(prev => {
      const current = prev[questionId] || []
      if (isMultiple) {
        return current.includes(optionId)
          ? { ...prev, [questionId]: current.filter(id => id !== optionId) }
          : { ...prev, [questionId]: [...current, optionId] }
      } else {
        return { ...prev, [questionId]: [optionId] }
      }
    })
  }

  // Confirmar respuesta de la pregunta actual
  const confirmAnswer = () => {
    const qId = current.id
    if (!selectedAnswers[qId]?.length) return
    setSubmitted(prev => ({ ...prev, [qId]: true }))
  }

  // Calcular si la respuesta es correcta
  const isCorrect = (questionId) => {
    const q = questions.find(q => q.id === questionId)
    const selected = selectedAnswers[questionId] || []
    const correct = q.correct
    return correct.length === selected.length &&
      correct.every(c => selected.includes(c))
  }

  // Finalizar quiz y mostrar puntuación
  const finishQuiz = () => {
    let correctCount = 0
    questions.forEach(q => {
      if (isCorrect(q.id)) correctCount++
    })
    setScore(correctCount)
  }

  // Reiniciar quiz
  const restartQuiz = () => {
    setCurrentIndex(0)
    setSelectedAnswers({})
    setSubmitted({})
    setScore(null)
    setShowReview(false)
  }

  // Colores de opciones según estado
  const getOptionStyle = (questionId, optionId, question) => {
    const isSelected = (selectedAnswers[questionId] || []).includes(optionId)
    const isRevealed = submitted[questionId]
    const isCorrectOption = question.correct.includes(optionId)

    if (!isRevealed) {
      return isSelected
        ? 'border-orange-500 bg-orange-900/30 text-white'
        : 'border-gray-600 bg-gray-800 text-gray-300 hover:border-gray-500 hover:bg-gray-700'
    }

    if (isCorrectOption) return 'border-green-500 bg-green-900/40 text-green-300'
    if (isSelected && !isCorrectOption) return 'border-red-500 bg-red-900/40 text-red-300'
    return 'border-gray-700 bg-gray-800 text-gray-500'
  }

  const title = data.title || fallbackTitle

  // ─── Vista de puntuación final ───────────────────────────────────────────

  if (score !== null && !showReview) {
    const percentage = Math.round((score / totalQuestions) * 100)
    const passed = percentage >= 72 // umbral orientativo (720/1000)

    return (
      <div className="p-6 max-w-2xl mx-auto">
        <div className="bg-gray-800 rounded-2xl p-8 border border-gray-700 text-center">
          {passed
            ? <Icon.Confetti size={56} weight="regular" className="text-green-400 mx-auto mb-4" aria-hidden="true" />
            : <Icon.Book size={56} weight="regular" className="text-orange-400 mx-auto mb-4" aria-hidden="true" />}
          <h2 className="text-2xl font-bold text-white mb-2">
            {passed ? '¡Excelente trabajo!' : 'Sigue practicando'}
          </h2>
          <div className={`text-5xl font-bold my-6 font-data ${passed ? 'text-green-400' : 'text-orange-400'}`}>
            {score}/{totalQuestions}
          </div>
          <p className="text-gray-300 text-lg mb-2">{percentage}% de respuestas correctas</p>
          <p className="text-gray-500 text-sm mb-8">
            {passed
              ? 'Superas el umbral orientativo de 720/1000 del examen real.'
              : 'El examen real requiere 720/1000. ¡Repasa los dominios fallados!'}
          </p>
          <div className="flex gap-3 justify-center flex-wrap">
            <button
              onClick={() => setShowReview(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-6 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-800"
            >
              Ver revisión completa
            </button>
            <button
              onClick={restartQuiz}
              className="bg-orange-500 hover:bg-orange-600 text-white font-semibold py-2 px-6 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-800"
            >
              Repetir cuestionario
            </button>
          </div>
        </div>
      </div>
    )
  }

  // ─── Vista de revisión completa ──────────────────────────────────────────

  if (showReview) {
    return (
      <div className="p-6 max-w-2xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-white">Revisión completa</h2>
          <button
            onClick={restartQuiz}
            className="text-sm bg-orange-500 hover:bg-orange-600 text-white py-1.5 px-4 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-950"
          >
            Repetir
          </button>
        </div>
        <div className="space-y-4">
          {questions.map((q, idx) => {
            const correct = isCorrect(q.id)
            const selected = selectedAnswers[q.id] || []
            return (
              <div
                key={q.id}
                className={`rounded-xl p-5 border ${correct ? 'border-green-700 bg-green-900/20' : 'border-red-700 bg-red-900/20'}`}
              >
                <div className="flex gap-2 mb-3">
                  <span className={`text-lg ${correct ? 'text-green-400' : 'text-red-400'}`}>
                    {correct ? '✓' : '✗'}
                  </span>
                  <p className="text-white text-sm font-medium">
                    P{idx + 1}: {q.question}
                  </p>
                </div>
                <div className="space-y-1 mb-3">
                  {q.options.map(opt => {
                    const isRight = q.correct.includes(opt.id)
                    const wasSelected = selected.includes(opt.id)
                    return (
                      <div
                        key={opt.id}
                        className={`text-xs px-3 py-1.5 rounded flex items-center gap-2 ${
                          isRight ? 'bg-green-900/40 text-green-300' :
                          wasSelected ? 'bg-red-900/40 text-red-300' :
                          'text-gray-500'
                        }`}
                      >
                        <span className="font-bold">{opt.id}.</span>
                        <span>{opt.text}</span>
                        {isRight && <span className="ml-auto">✓ Correcta</span>}
                        {wasSelected && !isRight && <span className="ml-auto">✗ Tu respuesta</span>}
                      </div>
                    )
                  })}
                </div>
                <p className="text-gray-400 text-xs bg-gray-800 rounded-lg p-3 flex items-start gap-1.5">
                  <Icon.Tip size={14} weight="regular" className="text-orange-400 shrink-0 mt-0.5" aria-hidden="true" />
                  <span>{q.explanation}</span>
                </p>
                {q.why && (
                  <p className="text-gray-500 text-xs bg-gray-800/60 rounded-lg p-3 mt-2 whitespace-pre-line">
                    {q.why}
                  </p>
                )}
                {q.serviceGraph && (
                  <ServiceGraph nodes={q.serviceGraph.nodes} edges={q.serviceGraph.edges} />
                )}
              </div>
            )
          })}
        </div>
      </div>
    )
  }

  // ─── Vista de pregunta actual ────────────────────────────────────────────

  const qId = current.id
  const isCurrentSubmitted = submitted[qId]
  const currentSelected = selectedAnswers[qId] || []
  const canConfirm = currentSelected.length > 0 && !isCurrentSubmitted

  return (
    <div className="p-6 max-w-2xl mx-auto">
      {/* Título */}
      <div className="mb-6">
        <h1 className="text-xl font-bold text-white">{title}</h1>
        <p className="text-gray-400 text-sm mt-1">
          Pregunta {currentIndex + 1} de {totalQuestions} · {answeredCount} respondidas
          {current.domain && <> · Dominio: {current.domain}</>}
        </p>
      </div>

      {/* Barra de progreso */}
      <div className="h-2 bg-gray-800 rounded-full mb-6">
        <div
          className={`h-2 ${PROGRESS_BAR_COLORS[accentColor] || PROGRESS_BAR_COLORS.orange} rounded-full transition-all duration-300`}
          style={{ width: `${(answeredCount / totalQuestions) * 100}%` }}
        />
      </div>

      {/* Tarjeta de pregunta */}
      <div className="bg-gray-800 rounded-2xl p-6 border border-gray-700 mb-4">
        {current.multiple && (
          <div className="inline-flex items-center gap-1.5 bg-blue-900/50 border border-blue-700 text-blue-300 text-xs px-3 py-1 rounded-full mb-3">
            <Icon.CheckSquare size={14} weight="regular" aria-hidden="true" />
            Selecciona {current.correct.length} respuestas
          </div>
        )}

        <p className="text-white font-medium text-base mb-4">{current.question}</p>

        {/* Opciones */}
        <div className="space-y-2.5">
          {current.options.map(opt => (
            <button
              key={opt.id}
              onClick={() => toggleOption(qId, opt.id, current.multiple)}
              disabled={isCurrentSubmitted}
              className={`w-full text-left flex items-start gap-3 p-3 rounded-xl border transition-all duration-200 cursor-pointer disabled:cursor-not-allowed focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 ${getOptionStyle(qId, opt.id, current)}`}
            >
              <span className="font-bold text-sm min-w-[20px]">{opt.id}.</span>
              <span className="text-sm">{opt.text}</span>
            </button>
          ))}
        </div>

        {/* Explicación tras confirmar */}
        {isCurrentSubmitted && (
          <div className={`mt-4 p-4 rounded-xl border text-sm ${
            isCorrect(qId)
              ? 'bg-green-900/30 border-green-700 text-green-300'
              : 'bg-red-900/30 border-red-700 text-red-300'
          }`}>
            <p className="font-semibold mb-1 flex items-center gap-1.5">
              {isCorrect(qId)
                ? <Icon.Success size={16} weight="regular" aria-hidden="true" />
                : <Icon.Error size={16} weight="regular" aria-hidden="true" />}
              {isCorrect(qId) ? '¡Correcto!' : 'Incorrecto'}
            </p>
            <p className="text-gray-300 text-xs">{current.explanation}</p>
            {current.serviceGraph && (
              <ServiceGraph nodes={current.serviceGraph.nodes} edges={current.serviceGraph.edges} />
            )}
          </div>
        )}
      </div>

      {/* Botones de navegación */}
      <div className="flex justify-between items-center gap-3">
        <button
          onClick={() => setCurrentIndex(i => Math.max(0, i - 1))}
          disabled={currentIndex === 0}
          className="px-4 py-2 text-sm text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 rounded"
        >
          ← Anterior
        </button>

        <div className="flex gap-2">
          {!isCurrentSubmitted ? (
            <button
              onClick={confirmAnswer}
              disabled={!canConfirm}
              className="bg-orange-500 hover:bg-orange-600 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold py-2 px-5 rounded-lg text-sm cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-950"
            >
              Confirmar
            </button>
          ) : currentIndex < totalQuestions - 1 ? (
            <button
              onClick={() => setCurrentIndex(i => i + 1)}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-5 rounded-lg text-sm cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-950"
            >
              Siguiente →
            </button>
          ) : (
            <button
              onClick={finishQuiz}
              className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-5 rounded-lg text-sm cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-950 inline-flex items-center gap-1.5"
            >
              Ver resultado
              <Icon.Simulacro size={16} weight="regular" aria-hidden="true" />
            </button>
          )}
        </div>
      </div>

      {/* Navegación por número */}
      <div className="mt-4 flex flex-wrap gap-1.5 justify-center">
        {questions.map((q, idx) => (
          <button
            key={q.id}
            onClick={() => setCurrentIndex(idx)}
            className={`w-7 h-7 text-xs rounded-full font-medium transition-colors ${
              idx === currentIndex ? 'bg-orange-500 text-white' :
              submitted[q.id] ? (isCorrect(q.id) ? 'bg-green-700 text-green-200' : 'bg-red-700 text-red-200') :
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
