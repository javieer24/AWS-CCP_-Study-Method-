// Simulator.jsx — Simulacro de examen completo (65 preguntas, ponderadas por dominio)

import React from 'react'
import Quiz from './Quiz'

export default function Simulator() {
  return (
    <Quiz
      endpoint="/content/simulator"
      title="Simulacro de Examen — AWS SAA-C03"
      accentColor="purple"
    />
  )
}
