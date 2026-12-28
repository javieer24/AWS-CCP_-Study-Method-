// Dashboard.jsx — Contenedor principal del área de estudio

import React, { useState } from 'react'
import { Routes, Route, Link, useParams } from 'react-router-dom'
import Sidebar from './Sidebar'
import Quiz from './Quiz'
import DomainQuiz from './DomainQuiz'
import Simulator from './Simulator'
import MemoCards from './MemoCards'
import StudyPlan from './StudyPlan'
import { useAuth } from '../context/AuthContext'
import { axios } from '../context/AuthContext'

// Pantalla de bienvenida del dashboard
function Home() {
  const { user } = useAuth()
  const [downloadingPdf, setDownloadingPdf] = useState(false)
  const [pdfError, setPdfError] = useState('')

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true)
    setPdfError('')
    try {
      const response = await axios.get('/api/study-guide/pdf', { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }))
      const link = document.createElement('a')
      link.href = url
      link.download = 'AWS_SAA-C03_Guia_Estudio.pdf'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch {
      setPdfError('No se pudo descargar el PDF. Intenta de nuevo.')
    } finally {
      setDownloadingPdf(false)
    }
  }

  const cards = [
    {
      to: '/dashboard/simulacro',
      icon: '🎯',
      title: 'Simulacro de Examen',
      description: '65 preguntas ponderadas por dominio, igual que el examen real (130 min)',
      color: 'from-purple-900 to-purple-800',
      border: 'border-purple-700'
    },
    {
      to: '/dashboard/dominio/SEC',
      icon: '🔐',
      title: 'Security — 30%',
      description: 'IAM, cifrado, KMS, Security Groups, GuardDuty y mas',
      color: 'from-red-900 to-red-800',
      border: 'border-red-700'
    },
    {
      to: '/dashboard/dominio/RES',
      icon: '🛡️',
      title: 'Resilience — 26%',
      description: 'Multi-AZ, DR, backups, RPO/RTO, mensajeria desacoplada',
      color: 'from-blue-900 to-blue-800',
      border: 'border-blue-700'
    },
    {
      to: '/dashboard/dominio/PERF',
      icon: '⚡',
      title: 'Performance — 24%',
      description: 'EC2, EBS, S3, CloudFront, caching y escalabilidad',
      color: 'from-green-900 to-green-800',
      border: 'border-green-700'
    },
    {
      to: '/dashboard/dominio/COST',
      icon: '💰',
      title: 'Cost Optimization — 20%',
      description: 'Modelos de precio, lifecycle policies, Cost Explorer',
      color: 'from-orange-900 to-orange-800',
      border: 'border-orange-700'
    },
    {
      to: '/dashboard/flashcards',
      icon: '🧠',
      title: 'Flashcards',
      description: '198 tarjetas de repaso rapido para antes del examen',
      color: 'from-pink-900 to-pink-800',
      border: 'border-pink-700'
    },
    {
      to: '/dashboard/plan',
      icon: '📅',
      title: 'Plan Zero to Hero',
      description: '12 semanas / 4 fases para preparar el examen desde cero',
      color: 'from-teal-900 to-teal-800',
      border: 'border-teal-700'
    },
  ]

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Saludo */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">
          ¡Bienvenido, {user?.name?.split(' ')[0]}! 👋
        </h1>
        <p className="text-gray-400 mt-1">
          Prepárate para obtener tu certificación AWS Solutions Architect Associate
        </p>
      </div>

      {/* Badge del examen */}
      <div className="bg-gradient-to-r from-orange-900/50 to-yellow-900/50 border border-orange-700 rounded-xl p-4 mb-6 flex items-start gap-4">
        <div className="text-4xl">🏆</div>
        <div className="flex-1">
          <h2 className="text-orange-300 font-bold">AWS Certified Solutions Architect — Associate (SAA-C03)</h2>
          <p className="text-gray-400 text-sm mt-1">
            Examen de 65 preguntas · 130 minutos · Puntaje minimo: 720/1000 · Precio: $150 USD
          </p>
          <p className="text-gray-500 text-xs mt-1">
            Security 30% · Resilience 26% · Performance 24% · Cost Optimization 20%
          </p>
        </div>
      </div>

      {/* Botón descarga PDF */}
      <div className="mb-6">
        <button
          onClick={handleDownloadPdf}
          disabled={downloadingPdf}
          className="w-full sm:w-auto flex items-center justify-center gap-2 bg-orange-600 hover:bg-orange-500 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold px-5 py-2.5 rounded-xl transition-colors"
        >
          {downloadingPdf ? (
            <>
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              <span>Generando PDF...</span>
            </>
          ) : (
            <>
              <span>📄</span>
              <span>Descargar Guia PDF</span>
            </>
          )}
        </button>
        {pdfError && (
          <p className="text-red-400 text-xs mt-2">{pdfError}</p>
        )}
      </div>

      {/* Tarjetas de módulos */}
      <h2 className="text-lg font-semibold text-gray-200 mb-4">Módulos de estudio</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cards.map((card) => (
          <Link
            key={card.to}
            to={card.to}
            className={`bg-gradient-to-br ${card.color} border ${card.border} rounded-xl p-5 hover:scale-[1.02] transition-transform`}
          >
            <div className="text-3xl mb-3">{card.icon}</div>
            <h3 className="text-white font-bold mb-1">{card.title}</h3>
            <p className="text-gray-300 text-sm">{card.description}</p>
          </Link>
        ))}
      </div>

      {/* Consejos del examen */}
      <div className="mt-6 bg-gray-800 rounded-xl p-5 border border-gray-700">
        <h3 className="text-gray-200 font-semibold mb-3">💡 Temas mas evaluados en el examen</h3>
        <ul className="text-gray-400 text-sm space-y-1">
          <li>• IAM: roles de instancia, principio de minimo privilegio, politicas con alcance preciso</li>
          <li>• Alta disponibilidad: Multi-AZ, Auto Scaling, Load Balancing</li>
          <li>• Diseño para recuperacion de desastres: RPO vs RTO, estrategias de DR</li>
          <li>• Eleccion del almacenamiento optimo: EBS vs S3 vs clases de S3</li>
          <li>• Opciones de precio EC2: On-Demand, Reserved, Spot, Savings Plans, Dedicated Host</li>
          <li>• Desacoplamiento con SQS, SNS y EventBridge</li>
          <li>• Palabras clave trampa: "most cost-effective", "least operational overhead", "highly available"</li>
        </ul>
      </div>
    </div>
  )
}

function DomainQuizRoute() {
  const { domain } = useParams()
  return <DomainQuiz domain={domain.toUpperCase()} />
}

function DomainFlashcardsRoute() {
  const { domain } = useParams()
  return <MemoCards domain={domain.toUpperCase()} />
}

export default function Dashboard() {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="flex h-screen bg-gray-950 overflow-hidden">
      {/* Sidebar */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      {/* Contenido principal */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Header móvil */}
        <header className="lg:hidden flex items-center justify-between px-4 py-3 bg-gray-900 border-b border-gray-800">
          <button
            onClick={() => setSidebarOpen(true)}
            className="text-gray-300 hover:text-white p-1"
          >
            ☰
          </button>
          <span className="text-white font-semibold">AWS SAA-C03 Study</span>
          <div className="w-8" /> {/* Espaciador */}
        </header>

        {/* Área de scroll */}
        <main className="flex-1 overflow-y-auto bg-gray-950">
          <Routes>
            <Route index element={<Home />} />
            <Route path="simulacro" element={<Simulator />} />
            <Route path="dominio/:domain" element={<DomainQuizRoute />} />
            <Route path="flashcards" element={<MemoCards />} />
            <Route path="flashcards/:domain" element={<DomainFlashcardsRoute />} />
            <Route path="banco" element={<Quiz endpoint="/content/questions" title="Banco de Preguntas" />} />
            <Route path="plan" element={<StudyPlan />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
