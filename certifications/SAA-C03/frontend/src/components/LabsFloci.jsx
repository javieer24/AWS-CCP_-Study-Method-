// LabsFloci.jsx — Labs interactivos EN VIVO contra Floci (emulador local de AWS)
//
// Floci corre en Docker en localhost:4566. El BACKEND (no este navegador)
// ejecuta las llamadas reales con boto3 y devuelve el resultado real, que
// aquí se muestra tal cual — sin datos inventados.

import React, { useEffect, useState } from 'react'
import { axios } from '../context/AuthContext'
import { Icon } from './icons'

const DEMOS = [
  {
    key: 's3',
    endpoint: '/labs/floci/s3',
    icon: Icon.Bucket,
    title: 'S3 — bucket, objeto, URL prefirmada y lifecycle',
    description:
      'Crea un bucket, sube un objeto, genera una URL prefirmada y define una regla de lifecycle (a Standard-IA a los 30 días). Limpia todo al final.',
    color: 'border-orange-700',
  },
  {
    key: 'sqs-fifo',
    endpoint: '/labs/floci/sqs-fifo',
    icon: Icon.Queue,
    title: 'SQS FIFO — orden garantizado por MessageGroupId',
    description:
      'Envía mensajes de dos "clientes" distintos a una cola FIFO y los recibe en el orden real. Tema trampa: MessageGroupId agrupa el orden, NO es lo mismo que la partition key de Kinesis.',
    color: 'border-blue-700',
  },
  {
    key: 'kinesis',
    endpoint: '/labs/floci/kinesis',
    icon: Icon.Stream,
    title: 'Kinesis — partition key decide el shard, no el orden global',
    description:
      'Pone records con distintas partition keys y los lee agrupados por shard. Contrapunto directo de la demo SQS FIFO: aquí NO hay orden global garantizado, solo orden dentro del mismo shard.',
    color: 'border-teal-700',
  },
  {
    key: 'dynamodb',
    endpoint: '/labs/floci/dynamodb',
    icon: Icon.Table,
    title: 'DynamoDB — clave compuesta, query y modo on-demand',
    description:
      'Crea una tabla con clave de partición + clave de ordenamiento (composite key), inserta items y hace un query por partición. Exam topic: PAY_PER_REQUEST (on-demand) vs PROVISIONED.',
    color: 'border-indigo-700',
  },
  {
    key: 'lambda',
    endpoint: '/labs/floci/lambda',
    icon: 'λ',
    title: 'Lambda — función inline, invocación síncrona',
    description:
      'Crea una función Lambda trivial, la invoca síncronamente y muestra la respuesta real del runtime (Floci la ejecuta en un contenedor Docker real). Exam topic: invocación síncrona vs asíncrona.',
    color: 'border-yellow-700',
  },
  {
    key: 'sns',
    endpoint: '/labs/floci/sns',
    icon: Icon.Topic,
    title: 'SNS — fan-out a SQS',
    description:
      'Crea un topic SNS, suscribe una cola SQS y publica un mensaje que se recibe desde la cola. Exam topic clásico: "SNS fan-out a múltiples colas SQS" para desacoplar consumidores.',
    color: 'border-pink-700',
  },
  {
    key: 'iam-sts',
    endpoint: '/labs/floci/iam-sts',
    icon: Icon.Key,
    title: 'IAM + STS — rol, política y credenciales temporales',
    description:
      'Crea un rol IAM con trust policy, le adjunta una política gestionada y usa STS AssumeRole para obtener credenciales temporales con expiración. Exam topic: roles IAM vs usuarios con claves permanentes.',
    color: 'border-red-700',
  },
  {
    key: 'cloudformation',
    endpoint: '/labs/floci/cloudformation',
    icon: Icon.Package,
    title: 'CloudFormation — stack mínimo (IaC)',
    description:
      'Despliega un stack de CloudFormation (un bucket S3), espera CREATE_COMPLETE, muestra los recursos del stack y lo elimina. Exam topic: Infrastructure as Code y gestión de stacks.',
    color: 'border-purple-700',
  },
]

// Temas que el usuario ya documentó como NO fiablemente emulados por Floci.
const NOT_LIVE = [
  'VPC: routing avanzado, NAT Gateway, VPC Peering',
  'RDS Multi-AZ y Aurora (failover real, replicación)',
]

function ResultPanel({ result }) {
  if (!result) return null
  if (result.error) {
    return (
      <div className="mt-3 bg-red-950/50 border border-red-800 rounded-lg p-3 text-sm text-red-300 flex items-start gap-2">
        <Icon.Warning size={18} weight="regular" className="shrink-0 mt-0.5" aria-hidden="true" />
        <span>{result.error}</span>
      </div>
    )
  }
  return (
    <div className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-3 space-y-2">
      {result.steps.map((step, i) => (
        <div key={i} className="text-xs font-mono text-gray-300">
          <span className="text-green-400 inline-flex items-center gap-1">
            <Icon.Success size={14} weight="regular" aria-hidden="true" />
            {step.step}
          </span>
          <pre className="mt-1 whitespace-pre-wrap break-all text-gray-400">
            {JSON.stringify(
              Object.fromEntries(Object.entries(step).filter(([k]) => k !== 'step')),
              null,
              2
            )}
          </pre>
        </div>
      ))}
    </div>
  )
}

export default function LabsFloci() {
  const [health, setHealth] = useState(null)
  const [checkingHealth, setCheckingHealth] = useState(true)
  const [results, setResults] = useState({})
  const [running, setRunning] = useState(null)

  const checkHealth = async () => {
    setCheckingHealth(true)
    try {
      const res = await axios.get('/labs/floci/health')
      setHealth(res.data)
    } catch {
      setHealth({ available: false, error: 'No se pudo consultar el estado de Floci.' })
    } finally {
      setCheckingHealth(false)
    }
  }

  useEffect(() => {
    checkHealth()
  }, [])

  const runDemo = async (demo) => {
    setRunning(demo.key)
    try {
      const res = await axios.post(demo.endpoint)
      setResults((prev) => ({ ...prev, [demo.key]: res.data }))
    } catch (err) {
      setResults((prev) => ({
        ...prev,
        [demo.key]: {
          error:
            err.response?.data?.detail ||
            'No se pudo ejecutar el demo. Verifica que Floci esté corriendo.',
        },
      }))
    } finally {
      setRunning(null)
      checkHealth()
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-white mb-1 flex items-center gap-2">
        <Icon.Labs size={24} weight="regular" className="text-cyan-400" aria-hidden="true" />
        Labs Floci — ejecución en vivo
      </h1>
      <p className="text-gray-400 mb-4">
        Estos botones ejecutan llamadas AWS SDK reales (boto3) desde el backend contra Floci
        (emulador local en <code className="text-orange-300">localhost:4566</code>). No es texto
        instructivo: es el resultado real devuelto por Floci.
      </p>

      {/* Estado de Floci */}
      <div
        className={`rounded-xl p-4 mb-6 border ${
          checkingHealth
            ? 'bg-gray-800 border-gray-700'
            : health?.available
            ? 'bg-green-950/40 border-green-800'
            : 'bg-yellow-950/40 border-yellow-800'
        }`}
      >
        {checkingHealth ? (
          <p className="text-gray-400 text-sm">Comprobando si Floci está corriendo…</p>
        ) : health?.available ? (
          <p className="text-green-300 text-sm flex items-center gap-2">
            <Icon.Success size={18} weight="regular" className="shrink-0" aria-hidden="true" />
            Floci está corriendo en {health.endpoint}. Puedes ejecutar los demos.
          </p>
        ) : (
          <div className="text-yellow-300 text-sm space-y-2">
            <p className="flex items-start gap-2">
              <Icon.Warning size={18} weight="regular" className="shrink-0 mt-0.5" aria-hidden="true" />
              <span>Floci no está corriendo o no es alcanzable en localhost:4566.</span>
            </p>
            <p className="text-gray-400">
              Inícialo con:{' '}
              <code className="bg-gray-900 px-2 py-0.5 rounded text-orange-300">
                docker run -d --name floci -p 4566:4566 floci/floci
              </code>
            </p>
            <button
              onClick={checkHealth}
              className="text-xs bg-gray-700 hover:bg-gray-600 text-white px-3 py-1 rounded-md cursor-pointer inline-flex items-center gap-1.5 transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
            >
              <Icon.Retry size={14} weight="regular" aria-hidden="true" />
              Reintentar
            </button>
          </div>
        )}
      </div>

      {/* Demos */}
      <div className="space-y-4">
        {DEMOS.map((demo) => (
          <div key={demo.key} className={`bg-gray-900 border ${demo.color} rounded-xl p-4`}>
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="text-white font-semibold flex items-center gap-2">
                  {demo.key === 'lambda' ? (
                    <span className="text-lg leading-none w-5 text-center" aria-hidden="true">λ</span>
                  ) : (
                    <demo.icon size={20} weight="regular" className="text-orange-300 shrink-0" aria-hidden="true" />
                  )}
                  {demo.title}
                </h3>
                <p className="text-gray-400 text-sm mt-1">{demo.description}</p>
              </div>
              <button
                onClick={() => runDemo(demo)}
                disabled={running === demo.key}
                className="shrink-0 bg-orange-600 hover:bg-orange-500 disabled:bg-gray-700 disabled:cursor-not-allowed text-white text-sm font-semibold px-4 py-2 rounded-lg whitespace-nowrap cursor-pointer transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900"
              >
                {running === demo.key ? 'Ejecutando…' : 'Ejecutar demo'}
              </button>
            </div>
            <ResultPanel result={results[demo.key]} />
          </div>
        ))}
      </div>

      {/* Honestidad: qué NO es live */}
      <div className="mt-6 bg-gray-800 rounded-xl p-5 border border-gray-700">
        <h3 className="text-gray-200 font-semibold mb-2 flex items-center gap-2">
          <Icon.Info size={18} weight="regular" className="text-blue-400" aria-hidden="true" />
          No todo en el examen se puede emular en vivo
        </h3>
        <p className="text-gray-400 text-sm mb-2">
          Floci emula bien S3, SQS, Kinesis, DynamoDB, Lambda y SNS. Estos temas NO están
          disponibles como demo en vivo porque Floci no los emula de forma fiable — siguen
          siendo solo conceptuales en esta app:
        </p>
        <ul className="text-gray-400 text-sm space-y-1 list-disc list-inside">
          {NOT_LIVE.map((topic) => (
            <li key={topic}>{topic}</li>
          ))}
        </ul>
      </div>
    </div>
  )
}
