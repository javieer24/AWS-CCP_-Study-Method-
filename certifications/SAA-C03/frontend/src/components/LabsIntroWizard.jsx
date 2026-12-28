// LabsIntroWizard.jsx — Mini-wizard de 2 preguntas que se muestra antes de
// LabsFloci la primera vez en la sesión. Las respuestas NUNCA ocultan ni
// restringen nada: solo sugieren un orden/agrupación de las 16 demos
// existentes (ver tierOrder en LabsFloci.jsx). Es puramente cosmético.

import React, { useState } from 'react'
import { Icon } from './icons'

const GOAL_OPTIONS = [
  { value: 'focus', label: 'Reforzar un concepto específico' },
  { value: 'explore', label: 'Explorar todos los servicios' },
  { value: 'review', label: 'Repaso rápido antes del examen' },
]

const ROUTE_OPTIONS = [
  { value: 'easy', label: 'Fácil (servicios básicos)' },
  { value: 'intermediate', label: 'Intermedio' },
  { value: 'advanced', label: 'Avanzado (todo)' },
]

export default function LabsIntroWizard({ onComplete, onSkip }) {
  const [goal, setGoal] = useState(GOAL_OPTIONS[0].value)
  const [route, setRoute] = useState(ROUTE_OPTIONS[0].value)

  const handleSubmit = (e) => {
    e.preventDefault()
    onComplete({ goal, route })
  }

  return (
    <div className="bg-gray-900 border border-cyan-800 rounded-xl p-6 mb-6">
      <h2 className="text-white font-bold text-lg flex items-center gap-2 mb-1">
        <Icon.Labs size={22} weight="regular" className="text-cyan-400" aria-hidden="true" />
        Antes de empezar con los Labs
      </h2>
      <p className="text-gray-400 text-sm mb-5">
        Dos preguntas rápidas para sugerirte un orden de las 16 demos. No se oculta nada: siempre
        puedes ejecutar cualquier demo, sin importar lo que respondas aquí.
      </p>

      <form onSubmit={handleSubmit} className="space-y-5">
        <fieldset>
          <legend className="text-gray-200 text-sm font-semibold mb-2">
            ¿Cuál es tu objetivo?
          </legend>
          <div className="space-y-2">
            {GOAL_OPTIONS.map((opt) => (
              <label
                key={opt.value}
                className="flex items-center gap-2 text-sm text-gray-300 cursor-pointer"
              >
                <input
                  type="radio"
                  name="labs-wizard-goal"
                  value={opt.value}
                  checked={goal === opt.value}
                  onChange={() => setGoal(opt.value)}
                  className="accent-cyan-500"
                />
                {opt.label}
              </label>
            ))}
          </div>
        </fieldset>

        <fieldset>
          <legend className="text-gray-200 text-sm font-semibold mb-2">
            ¿Qué ruta prefieres?
          </legend>
          <div className="space-y-2">
            {ROUTE_OPTIONS.map((opt) => (
              <label
                key={opt.value}
                className="flex items-center gap-2 text-sm text-gray-300 cursor-pointer"
              >
                <input
                  type="radio"
                  name="labs-wizard-route"
                  value={opt.value}
                  checked={route === opt.value}
                  onChange={() => setRoute(opt.value)}
                  className="accent-cyan-500"
                />
                {opt.label}
              </label>
            ))}
          </div>
        </fieldset>

        <div className="flex items-center gap-3 pt-1">
          <button
            type="submit"
            className="bg-cyan-600 hover:bg-cyan-500 text-white text-sm font-semibold px-4 py-2 rounded-lg cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900"
          >
            Empezar
          </button>
          <button
            type="button"
            onClick={onSkip}
            className="text-gray-400 hover:text-white text-sm cursor-pointer transition-colors duration-200"
          >
            Omitir
          </button>
        </div>
      </form>
    </div>
  )
}
