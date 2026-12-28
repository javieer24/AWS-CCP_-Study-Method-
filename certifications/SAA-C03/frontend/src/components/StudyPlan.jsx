// StudyPlan.jsx — Plan de estudio Zero to Hero para el examen SAA-C03

import React, { useState } from 'react'
import { Icon } from './icons'

const phases = [
  {
    phase: 1,
    label: 'Fase 1',
    weeks: 'Semanas 1–3',
    domain: 'Security',
    pct: '30%',
    color: 'red',
    icon: Icon.Security,
    topics: [
      'IAM: usuarios, grupos, roles, políticas, instance profiles',
      'Modelo de responsabilidad compartida aplicado a EC2, S3, RDS',
      'KMS, CloudHSM, Secrets Manager: cifrado en reposo y en tránsito',
      'Security Groups vs NACLs',
      'GuardDuty, Macie, Inspector, Config, Security Hub',
      'VPC Endpoints para evitar tráfico por Internet público',
    ],
    tip: 'Es el dominio con mayor peso (30%). Practica escenarios de "menor privilegio posible" y "sin credenciales de larga duración".',
  },
  {
    phase: 2,
    label: 'Fase 2',
    weeks: 'Semanas 4–6',
    domain: 'Resilience',
    pct: '26%',
    color: 'blue',
    icon: Icon.Resilience,
    topics: [
      'Multi-AZ vs Multi-Region: RDS Multi-AZ, Read Replicas, Aurora Global Database',
      'Auto Scaling + Elastic Load Balancing para alta disponibilidad',
      'S3 versionado, replicación entre regiones (CRR)',
      'RPO y RTO: cómo se calculan y cómo se diseñan para cumplirlos',
      'Backup, DR: Backup & Restore, Pilot Light, Warm Standby, Multi-Site Active/Active',
      'SQS, SNS y colas de mensajes muertos (DLQ) para desacoplar componentes',
    ],
    tip: 'Memoriza bien la diferencia entre RPO (datos) y RTO (tiempo) — son la base de casi todas las preguntas de DR.',
  },
  {
    phase: 3,
    label: 'Fase 3',
    weeks: 'Semanas 7–9',
    domain: 'Performance',
    pct: '24%',
    color: 'green',
    icon: Icon.Performance,
    topics: [
      'Tipos de instancia EC2 y cuándo usar cada familia',
      'EBS: gp3 vs io2 vs st1 vs sc1, IOPS y throughput',
      'S3 Transfer Acceleration, Multipart Upload, Storage Classes',
      'CloudFront, Global Accelerator, Route 53 (latencia, geolocalización)',
      'ElastiCache (Redis/Memcached), DAX para DynamoDB',
      'Caching, auto scaling dinámico vs predictivo',
    ],
    tip: 'Las preguntas de performance suelen pedir "el servicio con MENOR latencia" o "el que escala automáticamente sin gestión manual".',
  },
  {
    phase: 4,
    label: 'Fase 4',
    weeks: 'Semanas 10–12',
    domain: 'Cost Optimization + Simulacros',
    pct: '20% + repaso',
    color: 'purple',
    icon: Icon.Cost,
    topics: [
      'Opciones de precio EC2: On-Demand, Reserved, Savings Plans, Spot, Dedicated Host',
      'S3 Lifecycle policies y clases de almacenamiento por costo',
      'Cost Explorer, Budgets, Trusted Advisor, Compute Optimizer',
      'Simulacro 1: 65 preguntas / 130 minutos — analiza resultado por dominio',
      'Repaso de dominios débiles usando las flashcards filtradas por dominio',
      'Simulacro 2 y 3 en condiciones reales antes del examen',
    ],
    tip: 'Si promedias 750+/1000 en los simulacros estás listo. El mínimo para aprobar es 720/1000.',
  },
]

const phaseColors = {
  red: {
    border: 'border-red-700', bg: 'bg-red-900/30', header: 'bg-red-900/60',
    title: 'text-red-200', badge: 'bg-red-800 text-red-200', dot: 'bg-red-400',
    tip: 'bg-red-900/20 border-red-800 text-red-300',
  },
  blue: {
    border: 'border-blue-700', bg: 'bg-blue-900/30', header: 'bg-blue-900/60',
    title: 'text-blue-200', badge: 'bg-blue-800 text-blue-200', dot: 'bg-blue-400',
    tip: 'bg-blue-900/20 border-blue-800 text-blue-300',
  },
  green: {
    border: 'border-green-700', bg: 'bg-green-900/30', header: 'bg-green-900/60',
    title: 'text-green-200', badge: 'bg-green-800 text-green-200', dot: 'bg-green-400',
    tip: 'bg-green-900/20 border-green-800 text-green-300',
  },
  purple: {
    border: 'border-purple-700', bg: 'bg-purple-900/30', header: 'bg-purple-900/60',
    title: 'text-purple-200', badge: 'bg-purple-800 text-purple-200', dot: 'bg-purple-400',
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
          12 semanas para obtener tu certificación AWS Solutions Architect Associate (SAA-C03)
        </p>
      </div>

      {/* Resumen del examen */}
      <div className="bg-gradient-to-r from-orange-900/40 to-yellow-900/40 border border-orange-700 rounded-xl p-4 mb-6">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
          {[
            { label: 'Preguntas', value: '65' },
            { label: 'Duracion', value: '130 min' },
            { label: 'Aprobar con', value: '720/1000' },
            { label: 'Precio', value: '$150 USD' },
          ].map(({ label, value }) => (
            <div key={label}>
              <p className="text-orange-300 font-bold text-lg font-data">{value}</p>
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
                className={`w-full flex items-center justify-between p-4 text-left cursor-pointer ${c.header} hover:opacity-90 transition-opacity duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-950`}
                onClick={() => toggle(p.phase)}
              >
                <div className="flex items-center gap-3">
                  <p.icon size={24} weight="regular" className={c.title} aria-hidden="true" />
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
        <h3 className="text-gray-200 font-semibold text-sm mb-3">Distribucion de dominios SAA-C03</h3>
        <div className="space-y-2">
          {[
            { label: 'Security', pct: 30, color: 'bg-red-500' },
            { label: 'Resilience', pct: 26, color: 'bg-blue-500' },
            { label: 'Performance', pct: 24, color: 'bg-green-500' },
            { label: 'Cost Optimization', pct: 20, color: 'bg-purple-500' },
          ].map(({ label, pct, color }) => (
            <div key={label} className="flex items-center gap-3">
              <div className="w-36 text-gray-400 text-xs shrink-0">{label}</div>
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
          Practica las preguntas por dominio en esta app, repasa las flashcards de los temas que
          más se te confunden, y realiza al menos 3 simulacros completos de 65 preguntas antes
          del examen real. El SAA-C03 se centra en elegir la solución MÁS adecuada entre varias
          válidas — presta atención a palabras como "most cost-effective", "least operational
          overhead" y "highly available".
        </p>
      </div>
    </div>
  )
}
