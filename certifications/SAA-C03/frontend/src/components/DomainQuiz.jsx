// DomainQuiz.jsx — Cuestionario filtrado por uno de los 4 dominios oficiales del SAA-C03

import React from 'react'
import Quiz from './Quiz'

const DOMAIN_INFO = {
  SEC: { label: 'Security', pct: 30, color: 'red' },
  RES: { label: 'Resilience', pct: 26, color: 'blue' },
  PERF: { label: 'Performance', pct: 24, color: 'green' },
  COST: { label: 'Cost Optimization', pct: 20, color: 'purple' },
}

export default function DomainQuiz({ domain }) {
  const info = DOMAIN_INFO[domain] || { label: domain, pct: '', color: 'orange' }

  return (
    <Quiz
      endpoint={`/content/domain/${domain}`}
      title={`${info.label} (${info.pct}%)`}
      accentColor={info.color}
    />
  )
}
