// StudyPlan.jsx — Plan de estudio Zero to Hero 8 semanas

import React, { useState } from 'react'

const phases = [
  {
    phase: 1,
    label: 'Fase 1',
    weeks: 'Semanas 1–2',
    domain: 'Cloud Concepts',
    pct: '24%',
    color: 'blue',
    icon: '☁️',
    topics: [
      'Qué es la nube y sus ventajas (agilidad, elasticidad, pay-as-you-go)',
      'Modelos de servicio: IaaS / PaaS / SaaS',
      'Modelos de despliegue: Pública, Privada, Híbrida',
      'Infraestructura global: Regiones / AZs / Edge Locations',
      'Modelo de Responsabilidad Compartida',
      'Introducción al Well-Architected Framework (6 pilares)',
    ],
    tip: 'Estos conceptos aparecen en ~16 preguntas. Son la base de todo lo demás — no los saltes.',
  },
  {
    phase: 2,
    label: 'Fase 2',
    weeks: 'Semanas 3–4',
    domain: 'Technology',
    pct: '34%',
    color: 'green',
    icon: '⚙️',
    topics: [
      'EC2: tipos de instancia, opciones de precio (On-Demand, Reserved, Spot, Host Dedicado)',
      'Lambda: serverless, triggers, casos de uso',
      'S3: clases de almacenamiento (Standard, IA, Glacier, Deep Archive)',
      'EBS: volúmenes, snapshots, Delete on Termination',
      'AMI y EC2 Image Builder',
      'RDS y DynamoDB: cuándo usar cada uno',
      'VPC: subredes, Security Groups, NACLs',
      'Route 53, CloudFront, Global Accelerator',
      'Snowball / Snowcone / Snowmobile: migración de datos masiva',
      'Contenedores: ECS, EKS, Fargate',
      'Auto Scaling y Elastic Load Balancing',
    ],
    tip: 'Bloque más grande del examen (~22 preguntas). Practica EC2, S3 y VPC hasta que sean automáticos.',
  },
  {
    phase: 3,
    label: 'Fase 3',
    weeks: 'Semanas 5–6',
    domain: 'Security + Billing',
    pct: '30% + 12%',
    color: 'orange',
    icon: '🔐',
    topics: [
      'IAM completo: usuarios, grupos, roles, políticas, MFA, principio de mínimo privilegio',
      'AWS Organizations y SCPs',
      'Compliance: HIPAA, SOC2, ISO 27001, PCI DSS',
      'GuardDuty vs Inspector vs Macie vs Config vs Security Hub',
      'Shield Standard vs Shield Advanced vs WAF',
      'KMS vs CloudHSM',
      'Modelos de precios EC2 (repaso)',
      'TCO Calculator vs Pricing Calculator',
      'Cost Explorer vs Budgets vs CUR',
      'Planes de soporte: Basic, Developer, Business, Enterprise',
      'Consolidated Billing y AWS Organizations',
    ],
    tip: 'Seguridad y Facturación juntas = 42% del examen. Enfócate en "cuándo usar X vs Y" para los servicios de seguridad.',
  },
  {
    phase: 4,
    label: 'Fase 4',
    weeks: 'Semanas 7–8',
    domain: 'Mock Exams & Revisión',
    pct: 'Todos los dominios',
    color: 'purple',
    icon: '🎯',
    topics: [
      'Simulacro 1: 65 preguntas / 90 minutos — analiza resultado por dominio',
      'Repaso de dominios débiles (ver porcentaje de acierto por tema)',
      'Simulacro 2: 65 preguntas / 90 minutos — mide mejora',
      'Repaso de palabras clave trampa del examen',
      'Simulacro 3 (examen final): condiciones reales, sin ayuda externa',
      'Revisión de tarjetas memo para los conceptos que se te olvidan',
      'Tips del día del examen: gestión del tiempo, eliminar opciones',
    ],
    tip: 'Si sacas 750+ en los simulacros, estás listo. Objetivo mínimo de aprobación: 700/1000.',
  },
]

const phaseColors = {
  blue: {
    border: 'border-blue-700',
    bg: 'bg-blue-900/30',
    header: 'bg-blue-900/60',
    title: 'text-blue-200',
    badge: 'bg-blue-800 text-blue-200',
    dot: 'bg-blue-400',
    tip: 'bg-blue-900/20 border-blue-800 text-blue-300',
  },
  green: {
    border: 'border-green-700',
    bg: 'bg-green-900/30',
    header: 'bg-green-900/60',
    title: 'text-green-200',
    badge: 'bg-green-800 text-green-200',
    dot: 'bg-green-400',
    tip: 'bg-green-900/20 border-green-800 text-green-300',
  },
  orange: {
    border: 'border-orange-700',
    bg: 'bg-orange-900/30',
    header: 'bg-orange-900/60',
    title: 'text-orange-200',
    badge: 'bg-orange-800 text-orange-200',
    dot: 'bg-orange-400',
    tip: 'bg-orange-900/20 border-orange-800 text-orange-300',
  },
  purple: {
    border: 'border-purple-700',
    bg: 'bg-purple-900/30',
    header: 'bg-purple-900/60',
    title: 'text-purple-200',
    badge: 'bg-purple-800 text-purple-200',
    dot: 'bg-purple-400',
    tip: 'bg-purple-900/20 border-purple-800 text-purple-300',
  },
}

export default function StudyPlan() {
  const [expanded, setExpanded] = useState(1)

  const toggle = (phase) => setExpanded(expanded === phase ? null : phase)

  return (
    <div className="p-6 max-w-3xl mx-auto">
      {/* Encabezado */}
      <div className="mb-6">
        <h1 className="text-xl font-bold text-white">Plan Zero to Hero</h1>
        <p className="text-gray-400 text-sm mt-1">
          8 semanas para obtener tu certificacion AWS Cloud Practitioner (CLF-C02)
        </p>
      </div>

      {/* Resumen del examen */}
      <div className="bg-gradient-to-r from-orange-900/40 to-yellow-900/40 border border-orange-700 rounded-xl p-4 mb-6">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
          {[
            { label: 'Preguntas', value: '65' },
            { label: 'Duracion', value: '90 min' },
            { label: 'Aprobar con', value: '700/1000' },
            { label: 'Precio', value: '$100 USD' },
          ].map(({ label, value }) => (
            <div key={label}>
              <p className="text-orange-300 font-bold text-lg">{value}</p>
              <p className="text-gray-400 text-xs">{label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Fases del plan */}
      <div className="space-y-3">
        {phases.map((p) => {
          const c = phaseColors[p.color]
          const isOpen = expanded === p.phase

          return (
            <div key={p.phase} className={`rounded-xl border ${c.border} overflow-hidden`}>
              {/* Header */}
              <button
                className={`w-full flex items-center justify-between p-4 text-left ${c.header} hover:opacity-90 transition-opacity`}
                onClick={() => toggle(p.phase)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl">{p.icon}</span>
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className={`font-bold ${c.title}`}>{p.label} — {p.domain}</span>
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${c.badge}`}>
                        {p.pct} del examen
                      </span>
                    </div>
                    <p className="text-gray-400 text-xs mt-0.5">{p.weeks}</p>
                  </div>
                </div>
                <span className="text-gray-400 text-lg ml-2">{isOpen ? '▲' : '▼'}</span>
              </button>

              {/* Contenido */}
              {isOpen && (
                <div className={`${c.bg} px-4 pb-4 pt-3`}>
                  <p className="text-gray-300 text-xs font-semibold uppercase tracking-wide mb-3">
                    Temas de esta fase:
                  </p>
                  <ul className="space-y-1.5 mb-4">
                    {p.topics.map((topic, i) => (
                      <li key={i} className="flex items-start gap-2 text-gray-300 text-sm">
                        <div className={`w-1.5 h-1.5 rounded-full ${c.dot} mt-1.5 shrink-0`} />
                        <span>{topic}</span>
                      </li>
                    ))}
                  </ul>
                  <div className={`rounded-lg border px-3 py-2 text-xs ${c.tip}`}>
                    <span className="font-bold">Consejo: </span>
                    {p.tip}
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Distribucion de dominios */}
      <div className="mt-6 bg-gray-800 rounded-xl border border-gray-700 p-4">
        <h3 className="text-gray-200 font-semibold text-sm mb-3">Distribucion de dominios CLF-C02</h3>
        <div className="space-y-2">
          {[
            { label: 'Technology', pct: 34, color: 'bg-green-500' },
            { label: 'Security & Compliance', pct: 30, color: 'bg-orange-500' },
            { label: 'Cloud Concepts', pct: 24, color: 'bg-blue-500' },
            { label: 'Billing & Pricing', pct: 12, color: 'bg-purple-500' },
          ].map(({ label, pct, color }) => (
            <div key={label} className="flex items-center gap-3">
              <div className="w-28 text-gray-400 text-xs shrink-0">{label}</div>
              <div className="flex-1 bg-gray-700 rounded-full h-2">
                <div
                  className={`${color} h-2 rounded-full`}
                  style={{ width: `${pct}%` }}
                />
              </div>
              <div className="w-8 text-gray-300 text-xs text-right">{pct}%</div>
            </div>
          ))}
        </div>
      </div>

      {/* Consejo final */}
      <div className="mt-4 bg-gray-800 rounded-xl border border-gray-700 p-4">
        <p className="text-gray-400 text-xs">
          <span className="text-gray-200 font-semibold">Estrategia de estudio: </span>
          Lee el contenido de cada fase, practica los quizzes y el simulador de esta app, y
          realiza 3 simulacros de 65 preguntas antes del examen. Si consigues 750+ de media en
          los simulacros, estas listo. El examen CCP no requiere saber codigo — se centra en
          conceptos y en saber CUANDO usar cada servicio.
        </p>
      </div>
    </div>
  )
}
