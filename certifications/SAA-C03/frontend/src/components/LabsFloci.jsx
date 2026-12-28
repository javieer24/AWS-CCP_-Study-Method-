// LabsFloci.jsx — Labs interactivos EN VIVO contra Floci (emulador local de AWS)
//
// Floci corre en Docker en localhost:4566. El BACKEND (no este navegador)
// ejecuta las llamadas reales con boto3 y devuelve el resultado real, que
// aquí se muestra tal cual — sin datos inventados.

import React, { useEffect, useState } from 'react'
import { axios } from '../context/AuthContext'
import { Icon } from './icons'
import LabsIntroWizard from './LabsIntroWizard'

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
  {
    key: 'step-functions',
    endpoint: '/labs/floci/step-functions',
    icon: Icon.Workflow,
    title: 'Step Functions — workflow de 3 estados en vivo',
    description:
      'Crea una state machine (Validate → Process → Notify), arranca una ejecución real y muestra el historial real de transiciones entre estados. Exam topic: orquestación serverless vs colas/eventos.',
    color: 'border-lime-700',
  },
  {
    key: 'eventbridge',
    endpoint: '/labs/floci/eventbridge',
    icon: Icon.Bus,
    title: 'EventBridge — regla con patrón filtra eventos',
    description:
      'Crea un event bus y una regla con un patrón de evento, con una cola SQS como target. Publica un evento que matchea y otro que no, y muestra que solo el que matchea llega a la cola. Exam topic: enrutamiento de eventos basado en reglas vs fan-out de SNS.',
    color: 'border-fuchsia-700',
  },
  {
    key: 'secrets-manager',
    endpoint: '/labs/floci/secrets-manager',
    icon: Icon.Secret,
    title: 'Secrets Manager — crear, leer y rotar un secreto',
    description:
      'Crea un secreto, lo recupera, lo rota con una nueva versión (AWSCURRENT) y muestra el cambio real de versión. Exam topic: nunca hardcodear credenciales, usar Secrets Manager (con rotación) en su lugar.',
    color: 'border-rose-700',
  },
  {
    key: 'ec2',
    endpoint: '/labs/floci/ec2',
    icon: Icon.Server,
    title: 'EC2 — instancia real + rol vía instance profile',
    description:
      'Crea un rol IAM y un instance profile, lanza una instancia EC2 (Floci la corre como un contenedor Docker real), espera a que quede "running" y muestra el IamInstanceProfile realmente adjunto. Exam topic: rol de instancia EC2 vs credenciales hardcodeadas. Termina la instancia al final.',
    color: 'border-amber-700',
  },
  {
    key: 'api-gateway',
    endpoint: '/labs/floci/api-gateway',
    icon: Icon.Route,
    title: 'API Gateway — REST API con integración MOCK',
    description:
      'Crea una REST API con un recurso y método GET con integración MOCK (sin Lambda), la despliega a un stage y la invoca de verdad contra el endpoint execute-api, mostrando la respuesta real. Exam topic: método, integración y despliegue de API Gateway.',
    color: 'border-sky-700',
  },
  {
    key: 'kms',
    endpoint: '/labs/floci/kms',
    icon: Icon.Vault,
    title: 'KMS — cifrado/descifrado real (envelope encryption)',
    description:
      'Crea una clave KMS simétrica real, cifra un texto plano, lo descifra y muestra el round-trip exacto sin exponer la clave. Crea un alias y activa la rotación automática. Exam topic: KMS vs CloudHSM, envelope encryption.',
    color: 'border-violet-700',
  },
  {
    key: 'cloudwatch',
    endpoint: '/labs/floci/cloudwatch',
    icon: Icon.Alarm,
    title: 'CloudWatch — métrica custom y alarma que transiciona de verdad',
    description:
      'Publica una métrica custom, crea una alarma cuyo umbral el propio dato rompe, y muestra la transición REAL de estado (no simulada) observada contra el evaluador de alarmas de Floci.',
    color: 'border-cyan-700',
  },
  {
    key: 'route53',
    endpoint: '/labs/floci/route53',
    icon: Icon.Dns,
    title: 'Route 53 — zona privada y registro A real',
    description:
      'Crea una hosted zone privada asociada a la VPC por defecto, crea un registro A y lo lee de vuelta con list_resource_record_sets. Exam topic: DNS privado dentro de una VPC.',
    color: 'border-emerald-700',
  },
]

// Nivel sugerido de cada demo — es solo una sugerencia visual de orden, NUNCA
// una restricción: las 16 demos siguen siempre completas y ejecutables sin
// importar qué respondió el usuario en el wizard (ver LabsIntroWizard.jsx).
const DEMO_TIER = {
  s3: 'easy',
  'sqs-fifo': 'easy',
  kinesis: 'easy',
  dynamodb: 'intermediate',
  lambda: 'intermediate',
  sns: 'intermediate',
  'secrets-manager': 'intermediate',
  route53: 'intermediate',
  'iam-sts': 'advanced',
  cloudformation: 'advanced',
  'step-functions': 'advanced',
  eventbridge: 'advanced',
  ec2: 'advanced',
  'api-gateway': 'advanced',
  kms: 'advanced',
  cloudwatch: 'advanced',
}

const TIER_META = {
  easy: { label: '🟢 Nivel fácil', route: 'easy' },
  intermediate: { label: '🟡 Nivel intermedio', route: 'intermediate' },
  advanced: { label: '🔴 Nivel avanzado', route: 'advanced' },
}

const DEFAULT_TIER_ORDER = ['easy', 'intermediate', 'advanced']

// Agrupa las 16 demos existentes por nivel y antepone el nivel elegido en el
// wizard (si lo hay) — solo reordena los grupos, nunca quita ni añade demos.
// Dentro de cada grupo se preserva el orden original del array DEMOS.
function buildTierGroups(preferredRoute) {
  const order = preferredRoute
    ? [preferredRoute, ...DEFAULT_TIER_ORDER.filter((t) => t !== preferredRoute)]
    : DEFAULT_TIER_ORDER

  return order
    .map((tier) => ({
      tier,
      meta: TIER_META[tier],
      demos: DEMOS.filter((d) => DEMO_TIER[d.key] === tier),
    }))
    .filter((group) => group.demos.length > 0)
}

const WIZARD_DISMISSED_KEY = 'labs_wizard_dismissed'
const WIZARD_PREFS_KEY = 'labs_wizard_prefs'

function readStoredPrefs() {
  try {
    const raw = window.sessionStorage.getItem(WIZARD_PREFS_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

// Temas que el usuario ya documentó como NO fiablemente emulados por Floci.
const NOT_LIVE = [
  'VPC: routing avanzado, NAT Gateway, VPC Peering',
  'RDS Multi-AZ y Aurora (failover real, replicación)',
  'RDS motor real (Postgres/MySQL en Docker real): la API de control funciona, pero este backend no tiene ruta de red hacia el puerto interno del contenedor, así que no hay demo de conexión SQL en vivo',
  'ElastiCache (Redis/Valkey real en Docker): la API de control funciona, pero el contenedor de Floci de este entorno no publica el rango de puertos del proxy (6379-6399) al host, así que no hay ruta de red para conectar con redis-py en vivo — mismo problema de networking que RDS',
  'Auto Scaling Group + Load Balancer: fuera de alcance de esta ronda de demos por complejidad (requiere ALB + target group + launch template + ASG coordinados); queda como tema conceptual',
]

// Paleta de colores estable: cada "clave" (group_id de SQS, partition_key de
// Kinesis) recibe un color según el orden en que aparece por primera vez, así
// el mismo color siempre representa la misma clave dentro de una ejecución.
const COLOR_PALETTE = [
  { chip: 'bg-blue-500/90 border-blue-300 text-blue-50', dot: 'bg-blue-400' },
  { chip: 'bg-emerald-500/90 border-emerald-300 text-emerald-50', dot: 'bg-emerald-400' },
  { chip: 'bg-pink-500/90 border-pink-300 text-pink-50', dot: 'bg-pink-400' },
  { chip: 'bg-amber-500/90 border-amber-300 text-amber-50', dot: 'bg-amber-400' },
  { chip: 'bg-purple-500/90 border-purple-300 text-purple-50', dot: 'bg-purple-400' },
]

function colorMapFor(keys) {
  const map = {}
  let i = 0
  for (const k of keys) {
    if (k == null) continue
    if (!(k in map)) {
      map[k] = COLOR_PALETTE[i % COLOR_PALETTE.length]
      i += 1
    }
  }
  return map
}

function findStep(result, stepName) {
  return result?.steps?.find((s) => s.step === stepName)
}

/* ─── Animación SQS FIFO: mensajes entrando a la cola y saliendo en el
   orden REAL (order_received) devuelto por el backend. El mismo color =
   mismo MessageGroupId: se ve que un grupo mantiene su orden interno
   mientras distintos grupos se intercalan. ──────────────────────────── */
function SqsFifoAnimation({ result }) {
  const received = findStep(result, 'receive_messages_in_order')?.order_received
  if (!received || received.length === 0) return null

  const colors = colorMapFor(received.map((m) => m.group_id))
  const stepDelay = 0.28
  const queueDuration = received.length * stepDelay + 0.3

  return (
    <div
      key={JSON.stringify(received)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Entrando a la cola FIFO (orden de llegada)
      </p>
      <div className="flex items-center gap-2 mb-3 flex-wrap min-h-[2rem]">
        <Icon.Queue size={18} weight="regular" className="text-blue-300 shrink-0" />
        {received.map((m, i) => (
          <span
            key={`in-${i}`}
            className={`labs-anim-item inline-flex items-center px-2 py-1 rounded-md border text-[11px] font-mono ${colors[m.group_id]?.chip || 'bg-gray-600 border-gray-400 text-white'}`}
            style={{ animationName: 'labs-fade-up', animationDelay: `${i * stepDelay}s` }}
          >
            {m.group_id}
          </span>
        ))}
      </div>
      <div className="flex items-center gap-2 text-gray-600 text-xs mb-3">
        <span className="flex-1 border-t border-dashed border-gray-700" />
        orden real de salida (receive_message)
        <span className="flex-1 border-t border-dashed border-gray-700" />
      </div>
      <div className="flex items-center gap-2 flex-wrap min-h-[2rem]">
        {received.map((m, i) => (
          <span
            key={`out-${i}`}
            className={`labs-anim-item inline-flex items-center gap-1 px-2 py-1 rounded-md border text-[11px] font-mono ${colors[m.group_id]?.chip || 'bg-gray-600 border-gray-400 text-white'}`}
            style={{ animationName: 'labs-fade-down', animationDelay: `${queueDuration + i * stepDelay}s` }}
            title={m.body}
          >
            <span className={`w-1.5 h-1.5 rounded-full ${colors[m.group_id]?.dot || 'bg-gray-300'}`} />
            {i + 1}. {m.body}
          </span>
        ))}
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Cada color = un <code className="text-blue-300">MessageGroupId</code> distinto. Dentro del
        mismo color el orden nunca cambia; entre colores sí se intercalan.
      </p>
    </div>
  )
}

/* ─── Animación Kinesis: records agrupados por partition_key dentro del
   mismo shard — el contrapunto directo de SQS (allí el color se intercala
   en el orden de salida; aquí el color define la COLUMNA/agrupación). ──── */
function KinesisAnimation({ result }) {
  const records = findStep(result, 'read_records_by_shard')?.records
  if (!records || records.length === 0) return null

  const keys = [...new Set(records.map((r) => r.partition_key))]
  const colors = colorMapFor(keys)
  const grouped = keys.map((k) => ({
    key: k,
    shardId: records.find((r) => r.partition_key === k)?.shard_id,
    items: records.filter((r) => r.partition_key === k),
  }))

  return (
    <div
      key={JSON.stringify(records)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Records agrupados por partition key dentro del shard
      </p>
      <div className="flex items-start gap-3 flex-wrap">
        <div className="flex items-center gap-1.5 text-teal-300 text-xs font-mono pt-1 shrink-0">
          <Icon.Stream size={18} weight="regular" />
          shard
        </div>
        <div className="flex gap-3 flex-wrap">
          {grouped.map((g, gi) => (
            <div
              key={g.key}
              className="labs-anim-item border border-teal-800 rounded-lg p-2 bg-teal-950/30"
              style={{ animationName: 'labs-fly-in-x', animationDelay: `${gi * 0.15}s` }}
            >
              <div className="text-[10px] text-gray-500 font-mono mb-1">{g.key}</div>
              <div className="flex flex-col gap-1">
                {g.items.map((r, ri) => (
                  <span
                    key={ri}
                    className={`labs-anim-item flex items-center gap-1 px-2 py-0.5 rounded border text-[11px] font-mono ${colors[r.partition_key]?.chip}`}
                    style={{
                      animationName: 'labs-fade-up',
                      animationDelay: `${0.3 + gi * 0.15 + ri * 0.2}s`,
                    }}
                  >
                    <span className={`w-1.5 h-1.5 rounded-full ${colors[r.partition_key]?.dot}`} />
                    {r.data}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Mismo color = misma <code className="text-teal-300">partition_key</code> = quedan juntos en
        el mismo shard. No hay un orden global garantizado entre columnas distintas.
      </p>
    </div>
  )
}

/* ─── Animación S3: objeto subiendo al bucket y transición de lifecycle
   (Standard → Standard-IA) usando la regla real devuelta por el backend. ── */
function S3Animation({ result }) {
  const putStep = findStep(result, 'put_object')
  const lifecycleStep = findStep(result, 'lifecycle_rule')
  const rule = lifecycleStep?.rules?.[0]
  const transition = rule?.Transitions?.[0]
  if (!putStep) return null

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Objeto subido y transición de lifecycle
      </p>
      <div className="flex items-center gap-4 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1 text-orange-300"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <Icon.Bucket size={28} weight="regular" />
          <span className="text-[10px] font-mono text-gray-400">bucket</span>
        </div>
        <div
          className="labs-anim-item flex items-center"
          style={{ animationName: 'labs-fly-in-x', animationDelay: '0.3s' }}
        >
          <span className="px-2 py-1 rounded-md border border-orange-700 bg-orange-950/40 text-orange-200 text-[11px] font-mono">
            {putStep.key}
          </span>
        </div>
        {transition && (
          <>
            <div
              className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
              style={{ animationName: 'labs-arrow-grow', animationDelay: '0.9s' }}
            />
            <div
              className="labs-anim-item flex flex-col items-center gap-1"
              style={{ animationName: 'labs-fade-up', animationDelay: '1.2s' }}
            >
              <span
                className="px-2 py-1 rounded-md border border-cyan-700 bg-cyan-950/40 text-cyan-200 text-[11px] font-mono"
                style={{ animation: 'labs-pulse-scale 1.4s ease-in-out 1.4s 2' }}
              >
                {transition.StorageClass}
              </span>
              <span className="text-[10px] text-gray-500">a los {transition.Days} días</span>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

/* ─── Referencia estática S3: contenido educativo (clases de storage,
   purchasing N/A aquí, regla de lifecycle) que Floci NO puede demostrar en
   vivo porque son hechos de catálogo/billing de AWS, no comportamiento de
   API. Se muestra junto a la demo real, nunca la reemplaza. ────────────── */
const S3_STORAGE_CLASSES = [
  {
    name: 'S3 Standard',
    retrieval: 'Milisegundos',
    minDays: '—',
    useCase: 'Acceso frecuente, sin patrón predecible (web, apps)',
    trap: '"acceso frecuente" sin más detalle → Standard',
  },
  {
    name: 'Intelligent-Tiering',
    retrieval: 'Milisegundos',
    minDays: '—*',
    useCase: 'Patrón de acceso desconocido o cambiante',
    trap: '"patrón de acceso impredecible" / mueve tiers sin penalización',
  },
  {
    name: 'Standard-IA',
    retrieval: 'Milisegundos',
    minDays: '30',
    useCase: 'Infrecuente pero necesita acceso rápido (backups, DR)',
    trap: '"infrecuente pero rápido cuando se necesita"',
  },
  {
    name: 'One Zone-IA',
    retrieval: 'Milisegundos',
    minDays: '30',
    useCase: 'IA + datos recreables, no crítico multi-AZ (~20% más barato que IA)',
    trap: '"datos recreables" / "no necesita resiliencia multi-AZ"',
  },
  {
    name: 'Glacier Instant Retrieval',
    retrieval: 'Milisegundos',
    minDays: '90',
    useCase: 'Archivo de acceso raro (≈1x/trimestre) con lectura instantánea',
    trap: '"acceso trimestral" + "recuperación instantánea"',
  },
  {
    name: 'Glacier Flexible Retrieval',
    retrieval: 'Minutos (expedited) a horas (standard/bulk)',
    minDays: '90',
    useCase: 'Archivo con acceso ocasional, minutos/horas es aceptable',
    trap: '"recuperación en minutos a horas" / archivo ocasional',
  },
  {
    name: 'Glacier Deep Archive',
    retrieval: 'Horas (12h standard, 48h bulk)',
    minDays: '180',
    useCase: 'Retención legal/compliance 7-10 años, casi nunca accedido',
    trap: '"retención de 7-10 años" / storage más barato de AWS',
  },
  {
    name: 'Reduced Redundancy (RRS)',
    retrieval: 'Milisegundos',
    minDays: '—',
    useCase: 'LEGACY / DEPRECADA — AWS ya no la recomienda',
    trap: 'si aparece en el examen, casi siempre es un distractor obsoleto',
    legacy: true,
  },
]

function S3Reference() {
  return (
    <details className="mt-3 bg-gray-950 border border-orange-900/60 rounded-lg p-4 group">
      <summary className="text-xs font-mono text-orange-300 cursor-pointer select-none inline-flex items-center gap-1.5 hover:text-orange-200">
        <Icon.Info size={14} weight="regular" aria-hidden="true" />
        📚 Referencia rápida — clases de storage de S3
      </summary>
      <div className="mt-3 space-y-2">
        <p className="text-[11px] text-gray-500">
          Esto NO es una llamada en vivo: son hechos de catálogo/billing de AWS que Floci no
          puede demostrar (no hay diferencia real de costo o SLA en un emulador local). Se deja
          aquí fijo para tenerlo siempre presente mientras estudias.
        </p>
        <div className="grid grid-cols-[1.3fr_1fr_0.6fr_1.6fr] gap-x-2 gap-y-1 text-[11px] font-mono">
          <span className="text-gray-500 uppercase tracking-wide text-[10px]">Clase</span>
          <span className="text-gray-500 uppercase tracking-wide text-[10px]">Retrieval</span>
          <span className="text-gray-500 uppercase tracking-wide text-[10px]">Min. días</span>
          <span className="text-gray-500 uppercase tracking-wide text-[10px]">Trampa de examen</span>
          {S3_STORAGE_CLASSES.map((s) => (
            <React.Fragment key={s.name}>
              <span className={s.legacy ? 'text-gray-500 line-through decoration-red-600' : 'text-orange-200'}>
                {s.name}
              </span>
              <span className="text-gray-300">{s.retrieval}</span>
              <span className="text-gray-300">{s.minDays}</span>
              <span className="text-gray-400 normal-case">{s.trap}</span>
            </React.Fragment>
          ))}
        </div>
        <p className="text-[11px] text-gray-500">
          * Intelligent-Tiering no tiene mínimo de permanencia para cambiar de tier automático,
          pero sí cobra una tarifa de monitoreo por objeto.
        </p>
        <p className="text-[11px] text-cyan-300 border-t border-gray-800 pt-2">
          Regla real de lifecycle (la que acabas de ver en la demo de arriba): S3 exige un
          mínimo de <strong>30 días</strong> desde la creación del objeto antes de poder
          transicionarlo a cualquier clase IA — por eso la regla real usa exactamente{' '}
          <code className="text-cyan-200">Days: 30</code> hacia Standard-IA.
        </p>
      </div>
    </details>
  )
}

/* ─── Referencia estática EC2: familias de instancia y opciones de compra.
   Mismo motivo que S3Reference: son hechos de catálogo/billing, no algo
   que un emulador pueda "ejecutar en vivo". ──────────────────────────── */
const EC2_FAMILIES = [
  { name: 'General Purpose (M, T, A)', useCase: 'Balance CPU/memoria/red — apps de uso general, microservicios, dev/test' },
  { name: 'Compute Optimized (C)', useCase: 'Cómputo intensivo — batch, gaming servers, HPC, inferencia ML' },
  { name: 'Memory Optimized (R, X, z1d)', useCase: 'Bases de datos en memoria, caché, analítica en tiempo real' },
  { name: 'Storage Optimized (I, D, H)', useCase: 'I/O intensivo — NoSQL, data warehousing, sistemas de archivos distribuidos' },
  { name: 'Accelerated Computing (P, G, Inf, Trn)', useCase: 'GPU/ML — entrenamiento e inferencia, gráficos, HPC' },
]

const EC2_PURCHASING = [
  {
    name: 'On-Demand',
    discount: '0% (baseline)',
    commitment: 'Ninguno',
    bestFor: 'Carga nueva, impredecible o de corta duración',
    trap: '"sin compromiso" / "carga de trabajo nueva o impredecible"',
  },
  {
    name: 'Reserved — Standard',
    discount: 'hasta 72%',
    commitment: '1 o 3 años',
    bestFor: 'Uso estable y predecible a largo plazo',
    trap: '"no puede cambiar la familia/tipo de instancia reservada"',
  },
  {
    name: 'Reserved — Convertible',
    discount: 'hasta 54%',
    commitment: '1 o 3 años',
    bestFor: 'Estable pero puede necesitar cambiar de tipo de instancia',
    trap: '"flexibilidad para cambiar el tipo de instancia reservada"',
  },
  {
    name: 'Savings Plans — Compute',
    discount: 'hasta 66%',
    commitment: '1 o 3 años ($/hora)',
    bestFor: 'Flexibilidad entre EC2, Fargate y Lambda',
    trap: '"across EC2, Fargate y Lambda" / independiente de familia o región',
  },
  {
    name: 'Savings Plans — EC2 Instance',
    discount: 'hasta 72%',
    commitment: '1 o 3 años ($/hora)',
    bestFor: 'Máximo ahorro atado a una familia específica',
    trap: 'atado a familia+región, pero flexible en tamaño/SO/tenancy',
  },
  {
    name: 'Spot Instances',
    discount: 'hasta 90%',
    commitment: 'Ninguno (interrumpible)',
    bestFor: 'Tolerante a interrupciones — batch, CI/CD, big data',
    trap: '"tolerante a interrupciones" / aviso de 2 minutos antes de terminar',
  },
  {
    name: 'Dedicated Hosts',
    discount: 'Ninguno (más caro)',
    commitment: 'On-demand o reserva',
    bestFor: 'Licencias BYOL atadas a socket/core físico, compliance estricto',
    trap: '"licencias existentes atadas al hardware" / visibilidad de sockets físicos',
  },
  {
    name: 'Dedicated Instances',
    discount: 'Ninguno (más caro)',
    commitment: 'On-demand o reserva',
    bestFor: 'Aislamiento físico por compliance, sin control del host',
    trap: '"hardware dedicado a tu cuenta, sin visibilidad del host"',
  },
  {
    name: 'Capacity Reservations',
    discount: 'Ninguno por sí solas*',
    commitment: 'Sin compromiso de tiempo',
    bestFor: 'Garantizar capacidad en una AZ para un evento crítico',
    trap: '"garantizar que la capacidad esté disponible" sin compromiso de uso',
  },
]

function Ec2Reference() {
  return (
    <details className="mt-3 bg-gray-950 border border-amber-900/60 rounded-lg p-4 group">
      <summary className="text-xs font-mono text-amber-300 cursor-pointer select-none inline-flex items-center gap-1.5 hover:text-amber-200">
        <Icon.Info size={14} weight="regular" aria-hidden="true" />
        📚 Referencia rápida — familias y opciones de compra de EC2
      </summary>
      <div className="mt-3 space-y-3">
        <p className="text-[11px] text-gray-500">
          Esto NO es una llamada en vivo: son hechos de catálogo/billing de AWS (descuentos,
          compromisos) que ni Floci ni ningún emulador puede demostrar ejecutando una instancia.
          Se deja fijo aquí para tenerlo siempre presente mientras estudias.
        </p>

        <div>
          <p className="text-[10px] uppercase tracking-wide text-gray-500 mb-1">Familias de instancia</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {EC2_FAMILIES.map((f) => (
              <div key={f.name} className="border border-gray-800 rounded-md p-2 bg-gray-900/60">
                <p className="text-amber-200 text-[11px] font-mono font-semibold">{f.name}</p>
                <p className="text-gray-400 text-[11px] mt-0.5">{f.useCase}</p>
              </div>
            ))}
          </div>
        </div>

        <div>
          <p className="text-[10px] uppercase tracking-wide text-gray-500 mb-1">Opciones de compra</p>
          <div className="grid grid-cols-[1.1fr_0.7fr_0.9fr_1.8fr] gap-x-2 gap-y-1.5 text-[11px] font-mono">
            <span className="text-gray-500 uppercase tracking-wide text-[10px]">Opción</span>
            <span className="text-gray-500 uppercase tracking-wide text-[10px]">Descuento</span>
            <span className="text-gray-500 uppercase tracking-wide text-[10px]">Compromiso</span>
            <span className="text-gray-500 uppercase tracking-wide text-[10px]">Trampa de examen</span>
            {EC2_PURCHASING.map((p) => (
              <React.Fragment key={p.name}>
                <span className="text-amber-200">{p.name}</span>
                <span className="text-gray-300">{p.discount}</span>
                <span className="text-gray-300">{p.commitment}</span>
                <span className="text-gray-400 normal-case">{p.trap}</span>
              </React.Fragment>
            ))}
          </div>
          <p className="text-[11px] text-gray-500 mt-2">
            * Capacity Reservations no da descuento por sí sola; se combina con Reserved
            Instances o Savings Plans para mantener el descuento y además garantizar capacidad.
          </p>
        </div>
      </div>
    </details>
  )
}

/* ─── Animación SNS fan-out: un mensaje saliendo del topic hacia la(s)
   cola(s) suscritas realmente devueltas por el backend. ────────────────── */
function SnsAnimation({ result }) {
  const subscribeStep = findStep(result, 'subscribe_sqs_to_topic')
  const receiveStep = findStep(result, 'receive_from_queue')
  if (!subscribeStep) return null
  const messages = receiveStep?.messages?.length ? receiveStep.messages : ['(mensaje publicado)']

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Fan-out: topic → cola(s) suscrita(s)
      </p>
      <div className="flex items-center gap-4 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1 text-pink-300"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <Icon.Topic size={26} weight="regular" />
          <span className="text-[10px] font-mono text-gray-400">topic SNS</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.4s' }}
        />
        {messages.map((m, i) => (
          <div
            key={i}
            className="labs-anim-item flex flex-col items-center gap-1"
            style={{ animationName: 'labs-fade-up', animationDelay: `${0.7 + i * 0.2}s` }}
          >
            <Icon.Queue size={22} weight="regular" className="text-blue-300" />
            <span className="px-2 py-0.5 rounded border border-blue-700 bg-blue-950/40 text-blue-200 text-[10px] font-mono max-w-[10rem] truncate">
              {m}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

/* ─── Animación Step Functions: un token recorriendo secuencialmente los
   estados REALES devueltos por get_execution_history (mismo patrón de
   revelado secuencial que SQS FIFO, aplicado a nombres de estado en vez
   de mensajes en cola). ──────────────────────────────────────────────── */
function StepFunctionsAnimation({ result }) {
  const history = findStep(result, 'execution_history')?.transitions
  const pollStep = findStep(result, 'poll_execution')
  if (!history || history.length === 0) return null

  const entered = history.filter((t) => t.type === 'PassStateEntered')
  if (entered.length === 0) return null
  const stepDelay = 0.45

  return (
    <div
      key={JSON.stringify(history)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Transiciones reales de la ejecución (execution history)
      </p>
      <div className="flex items-center gap-2 flex-wrap">
        {entered.map((t, i) => (
          <React.Fragment key={t.state}>
            {i > 0 && (
              <div
                className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
                style={{ animationName: 'labs-arrow-grow', animationDelay: `${i * stepDelay - 0.15}s` }}
              />
            )}
            <div
              className="labs-anim-item flex flex-col items-center gap-1 border border-lime-700 bg-lime-950/30 rounded-lg px-3 py-2"
              style={{ animationName: 'labs-fade-up', animationDelay: `${i * stepDelay}s` }}
            >
              <span className="text-lime-200 text-[12px] font-mono font-semibold">{t.state}</span>
              <span className="text-[9px] text-gray-500 font-mono">{t.timestamp?.split(' ')[1]?.slice(0, 12)}</span>
            </div>
          </React.Fragment>
        ))}
        <div
          className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: `${entered.length * stepDelay - 0.15}s` }}
        />
        <span
          className="labs-anim-item px-2 py-1 rounded-md border border-green-700 bg-green-950/40 text-green-300 text-[11px] font-mono"
          style={{ animationName: 'labs-fade-up', animationDelay: `${entered.length * stepDelay}s` }}
        >
          {pollStep?.status || 'SUCCEEDED'}
        </span>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Cada caja es un estado real de la state machine (<code className="text-lime-300">Pass</code> states)
        con el timestamp real de entrada devuelto por Floci — no es una animación inventada.
      </p>
    </div>
  )
}

/* ─── Animación EventBridge: ambos eventos llegan a la regla, pero solo el
   que matchea el patrón sigue hacia la cola (contrapunto del fan-out SNS:
   aquí hay una bifurcación real match/no-match, no una copia a todos). ─── */
function EventBridgeAnimation({ result }) {
  const sentStep = findStep(result, 'put_events')
  const receivedStep = findStep(result, 'receive_from_queue')
  if (!sentStep?.sent) return null

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Evaluación real del patrón de la regla (EventPattern)
      </p>
      <div className="flex items-start gap-3 flex-wrap">
        <div className="flex flex-col gap-2">
          {sentStep.sent.map((e, i) => (
            <div
              key={e.detail_type}
              className="labs-anim-item flex items-center gap-2"
              style={{ animationName: 'labs-fade-up', animationDelay: `${i * 0.3}s` }}
            >
              <span className="px-2 py-1 rounded-md border border-fuchsia-700 bg-fuchsia-950/40 text-fuchsia-200 text-[11px] font-mono">
                {e.detail_type}
              </span>
              <span className="text-gray-600 text-xs">→</span>
              {e.matches_pattern ? (
                <Icon.Success size={16} weight="regular" className="text-green-400 shrink-0" />
              ) : (
                <Icon.Error size={16} weight="regular" className="text-red-400 shrink-0" />
              )}
            </div>
          ))}
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left mt-3"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.7s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1 mt-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '1s' }}
        >
          <Icon.Queue size={22} weight="regular" className="text-blue-300" />
          {(receivedStep?.arrived_detail_types || []).map((dt) => (
            <span
              key={dt}
              className="px-2 py-0.5 rounded border border-blue-700 bg-blue-950/40 text-blue-200 text-[10px] font-mono"
            >
              {dt}
            </span>
          ))}
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Solo el evento que matchea el <code className="text-fuchsia-300">EventPattern</code> de la
        regla llega a la cola SQS destino; el que no matchea se descarta en la evaluación.
      </p>
    </div>
  )
}

/* ─── Animación Secrets Manager: valor inicial tachándose y nueva versión
   (AWSCURRENT) apareciendo — mismo patrón de transición que la demo de S3
   (Standard → Standard-IA) aplicado a versiones de secreto. ────────────── */
function SecretsManagerAnimation({ result }) {
  const createStep = findStep(result, 'create_secret')
  const rotateStep = findStep(result, 'put_secret_value_rotate')
  const beforeStep = findStep(result, 'get_secret_value')
  const afterStep = findStep(result, 'get_secret_value_after_rotation')
  if (!createStep) return null

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Rotación real de versión del secreto
      </p>
      <div className="flex items-center gap-4 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <Icon.Secret size={26} weight="regular" className="text-rose-300" />
          <span className="px-2 py-0.5 rounded border border-gray-700 bg-gray-900 text-gray-400 text-[10px] font-mono line-through decoration-red-500">
            {beforeStep?.secret_value?.password || 'v1'}
          </span>
          <span className="text-[9px] text-gray-600 font-mono">{createStep.version_id?.slice(0, 8)}</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.4s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0.7s' }}
        >
          <span
            className="px-2 py-1 rounded-md border border-rose-700 bg-rose-950/40 text-rose-200 text-[11px] font-mono"
            style={{ animation: 'labs-pulse-scale 1.4s ease-in-out 0.9s 2' }}
          >
            {afterStep?.secret_value?.password || 'v2'}
          </span>
          <span className="text-[9px] text-green-400 font-mono">AWSCURRENT · {rotateStep?.new_version_id?.slice(0, 8)}</span>
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        {rotateStep?.version_changed
          ? 'El VersionId cambió de verdad tras put_secret_value — la rotación movió AWSCURRENT a la versión nueva.'
          : 'put_secret_value no generó una nueva versión.'}
      </p>
    </div>
  )
}

/* ─── Animación EC2: secuencia de "boot" (AMI → lanzando → running →
   rol IAM adjunto → terminada) usando los datos reales devueltos por
   run_instances / describe_instances / terminate_instances. ──────────── */
function Ec2Animation({ result }) {
  const runStep = findStep(result, 'run_instances')
  const waitStep = findStep(result, 'wait_running')
  const termStep = findStep(result, 'terminate_instances')
  if (!runStep) return null

  const profileArn = waitStep?.iam_instance_profile?.Arn
  const stages = [
    { label: runStep.image_id, sub: 'AMI' },
    { label: runStep.instance_type, sub: 'lanzando' },
    { label: waitStep?.state || 'running', sub: 'estado' },
  ]
  const stepDelay = 0.4

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Secuencia real de arranque de la instancia
      </p>
      <div className="flex items-center gap-2 flex-wrap">
        {stages.map((s, i) => (
          <React.Fragment key={s.sub}>
            {i > 0 && (
              <div
                className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
                style={{ animationName: 'labs-arrow-grow', animationDelay: `${i * stepDelay - 0.15}s` }}
              />
            )}
            <div
              className="labs-anim-item flex flex-col items-center gap-1 border border-amber-700 bg-amber-950/30 rounded-lg px-3 py-2"
              style={{ animationName: 'labs-fade-up', animationDelay: `${i * stepDelay}s` }}
            >
              <span className="text-amber-200 text-[12px] font-mono font-semibold">{s.label}</span>
              <span className="text-[9px] text-gray-500">{s.sub}</span>
            </div>
          </React.Fragment>
        ))}
        {profileArn && (
          <>
            <div
              className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
              style={{ animationName: 'labs-arrow-grow', animationDelay: `${stages.length * stepDelay - 0.15}s` }}
            />
            <div
              className="labs-anim-item flex flex-col items-center gap-1 border border-red-700 bg-red-950/30 rounded-lg px-3 py-2"
              style={{ animationName: 'labs-fade-up', animationDelay: `${stages.length * stepDelay}s` }}
            >
              <Icon.Key size={16} weight="regular" className="text-red-300" />
              <span className="text-red-200 text-[10px] font-mono max-w-[14rem] truncate" title={profileArn}>
                {profileArn.split('/').pop()}
              </span>
              <span className="text-[9px] text-gray-500">IAM instance profile</span>
            </div>
          </>
        )}
        <div
          className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: `${(stages.length + 1) * stepDelay - 0.15}s` }}
        />
        <span
          className="labs-anim-item px-2 py-1 rounded-md border border-gray-600 bg-gray-800/60 text-gray-300 text-[11px] font-mono"
          style={{ animationName: 'labs-fade-up', animationDelay: `${(stages.length + 1) * stepDelay}s` }}
        >
          {termStep?.final_state || 'terminated'}
        </span>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        {profileArn
          ? 'El campo IamInstanceProfile viene poblado de verdad en describe_instances: la instancia tiene un rol adjunto, no credenciales hardcodeadas.'
          : 'La instancia corrió sin instance profile adjunto.'}
      </p>
    </div>
  )
}

/* ─── Animación API Gateway: request real entrando al método/integración
   MOCK y la respuesta real devuelta por el gateway (contrapunto del
   patrón request/response, aplicado a un método HTTP en vez de a una cola). */
function ApiGatewayAnimation({ result }) {
  const deployStep = findStep(result, 'create_deployment')
  const invokeStep = findStep(result, 'invoke_real_request')
  if (!deployStep) return null

  let prettyBody = invokeStep?.response_body
  try {
    prettyBody = JSON.stringify(JSON.parse(invokeStep?.response_body), null, 0)
  } catch {
    // deja el body tal cual si no es JSON
  }

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Request real contra el endpoint desplegado (integración MOCK)
      </p>
      <div className="flex items-center gap-3 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1 text-sky-300"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <span className="px-2 py-1 rounded-md border border-sky-700 bg-sky-950/40 text-sky-200 text-[11px] font-mono">
            GET /demo
          </span>
          <span className="text-[9px] text-gray-500">stage: {deployStep.stage}</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.4s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0.7s' }}
        >
          <Icon.Route size={22} weight="regular" className="text-sky-300" />
          <span className="text-[9px] text-gray-500 font-mono">MOCK integration</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '1.0s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '1.3s' }}
        >
          <span
            className="px-2 py-1 rounded-md border border-green-700 bg-green-950/40 text-green-300 text-[11px] font-mono"
            style={{ animation: 'labs-pulse-scale 1.4s ease-in-out 1.5s 2' }}
          >
            {invokeStep?.status_code ?? 200}
          </span>
          <span className="text-[9px] text-gray-500 max-w-[16rem] truncate font-mono" title={prettyBody}>
            {prettyBody}
          </span>
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Respuesta real devuelta por Floci tras el deploy — no es texto inventado, es lo que el
        gateway respondió a la petición HTTP contra el endpoint desplegado.
      </p>
    </div>
  )
}

/* ─── Animación KMS: texto plano cifrándose y volviendo al mismo texto
   plano tras decrypt — mismo patrón visual que Secrets Manager (versión
   tachada → nueva), aplicado al round-trip cifrado/descifrado real. ───── */
function KmsAnimation({ result }) {
  const decryptStep = findStep(result, 'decrypt')
  const encryptStep = findStep(result, 'encrypt')
  const rotationStep = findStep(result, 'key_rotation_status')
  if (!decryptStep) return null

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-2">
        Round-trip real de cifrado/descifrado (AES-256-GCM)
      </p>
      <div className="flex items-center gap-4 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <Icon.Vault size={26} weight="regular" className="text-violet-300" />
          <span className="px-2 py-0.5 rounded border border-violet-700 bg-violet-950/40 text-violet-200 text-[10px] font-mono max-w-[12rem] truncate">
            {decryptStep.plaintext}
          </span>
          <span className="text-[9px] text-gray-500">plaintext</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.4s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0.7s' }}
        >
          <span className="px-2 py-1 rounded-md border border-gray-700 bg-gray-900 text-gray-400 text-[10px] font-mono">
            {encryptStep?.ciphertext_bytes} bytes cifrados
          </span>
          <span className="text-[9px] text-gray-500">CiphertextBlob</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '1.0s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '1.3s' }}
        >
          <span
            className="px-2 py-1 rounded-md border border-green-700 bg-green-950/40 text-green-300 text-[11px] font-mono"
            style={{ animation: 'labs-pulse-scale 1.4s ease-in-out 1.5s 2' }}
          >
            {decryptStep.plaintext}
          </span>
          <span className="text-[9px] text-gray-500">decrypt() == original</span>
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        {decryptStep.roundtrip_ok ? 'Round-trip exacto confirmado — la clave nunca sale de KMS.' : 'El round-trip no coincidió.'}
        {rotationStep?.rotation_enabled ? ' Rotación automática activada sobre esta clave.' : ''}
      </p>
    </div>
  )
}

/* ─── Animación CloudWatch: secuencia real de transiciones de estado de
   la alarma (mismo patrón de revelado secuencial que Step Functions,
   aplicado a OK/INSUFFICIENT_DATA → ALARM observado de verdad). ──────── */
function CloudWatchAnimation({ result }) {
  const pollStep = findStep(result, 'poll_alarm_state')
  const transitions = pollStep?.observed_transitions
  if (!transitions || transitions.length === 0) return null
  const stepDelay = 0.5

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Transiciones reales de estado de la alarma (describe_alarms)
      </p>
      <div className="flex items-center gap-2 flex-wrap">
        {transitions.map((t, i) => (
          <React.Fragment key={`${t.state}-${i}`}>
            {i > 0 && (
              <div
                className="labs-anim-item h-px w-8 bg-gray-600 origin-left"
                style={{ animationName: 'labs-arrow-grow', animationDelay: `${i * stepDelay - 0.2}s` }}
              />
            )}
            <div
              className={`labs-anim-item flex flex-col items-center gap-1 border rounded-lg px-3 py-2 ${
                t.state === 'ALARM'
                  ? 'border-red-700 bg-red-950/30'
                  : 'border-cyan-700 bg-cyan-950/30'
              }`}
              style={{ animationName: 'labs-fade-up', animationDelay: `${i * stepDelay}s` }}
            >
              <Icon.Alarm
                size={16}
                weight="regular"
                className={t.state === 'ALARM' ? 'text-red-300' : 'text-cyan-300'}
              />
              <span
                className={`text-[12px] font-mono font-semibold ${
                  t.state === 'ALARM' ? 'text-red-200' : 'text-cyan-200'
                }`}
              >
                {t.state}
              </span>
            </div>
          </React.Fragment>
        ))}
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        Cada caja es un estado real devuelto por <code className="text-cyan-300">describe_alarms</code> mientras
        el evaluador de Floci corría — no es una transición inventada.
      </p>
    </div>
  )
}

/* ─── Animación Route 53: nombre de registro resolviendo a la IP real
   devuelta por list_resource_record_sets — mismo patrón de flecha que
   API Gateway, aplicado a una consulta DNS en vez de HTTP. ──────────── */
function Route53Animation({ result }) {
  const listStep = findStep(result, 'list_resource_record_sets')
  const createStep = findStep(result, 'create_a_record')
  if (!listStep) return null

  return (
    <div
      key={JSON.stringify(result)}
      className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-4"
      aria-hidden="true"
    >
      <p className="text-[11px] uppercase tracking-wide text-gray-500 mb-3">
        Registro A real dentro de la zona privada
      </p>
      <div className="flex items-center gap-3 flex-wrap">
        <div
          className="labs-anim-item flex flex-col items-center gap-1 text-emerald-300"
          style={{ animationName: 'labs-fade-up', animationDelay: '0s' }}
        >
          <Icon.Dns size={24} weight="regular" />
          <span className="px-2 py-1 rounded-md border border-emerald-700 bg-emerald-950/40 text-emerald-200 text-[11px] font-mono">
            {createStep?.name}
          </span>
          <span className="text-[9px] text-gray-500">registro A</span>
        </div>
        <div
          className="labs-anim-item h-px w-10 bg-gray-600 origin-left"
          style={{ animationName: 'labs-arrow-grow', animationDelay: '0.5s' }}
        />
        <div
          className="labs-anim-item flex flex-col items-center gap-1"
          style={{ animationName: 'labs-fade-up', animationDelay: '0.9s' }}
        >
          <span
            className="px-2 py-1 rounded-md border border-green-700 bg-green-950/40 text-green-300 text-[11px] font-mono"
            style={{ animation: 'labs-pulse-scale 1.4s ease-in-out 1.1s 2' }}
          >
            {listStep.resolved_value}
          </span>
          <span className="text-[9px] text-gray-500">list_resource_record_sets</span>
        </div>
      </div>
      <p className="text-[11px] text-gray-500 mt-2">
        {listStep.record_found
          ? 'El registro existe y se lee de vuelta tal cual se creó — consultado vía API, no inventado.'
          : 'El registro no se encontró en la zona.'}
      </p>
    </div>
  )
}

const ANIMATIONS = {
  'sqs-fifo': SqsFifoAnimation,
  kinesis: KinesisAnimation,
  s3: S3Animation,
  sns: SnsAnimation,
  'step-functions': StepFunctionsAnimation,
  eventbridge: EventBridgeAnimation,
  'secrets-manager': SecretsManagerAnimation,
  ec2: Ec2Animation,
  'api-gateway': ApiGatewayAnimation,
  kms: KmsAnimation,
  cloudwatch: CloudWatchAnimation,
  route53: Route53Animation,
}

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
    <details className="mt-3 bg-gray-950 border border-gray-800 rounded-lg p-3 group" open={false}>
      <summary className="text-xs font-mono text-gray-400 cursor-pointer select-none inline-flex items-center gap-1.5 hover:text-gray-200">
        <Icon.Success size={14} weight="regular" aria-hidden="true" className="text-green-400" />
        Ver detalle técnico (JSON real devuelto por Floci)
      </summary>
      <div className="mt-2 space-y-2">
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
    </details>
  )
}

export default function LabsFloci() {
  const [health, setHealth] = useState(null)
  const [checkingHealth, setCheckingHealth] = useState(true)
  const [results, setResults] = useState({})
  const [running, setRunning] = useState(null)

  // Wizard introductorio: se muestra una vez por sesión (sessionStorage),
  // o cuando el usuario pulsa "Cambiar preferencias". Sus respuestas solo
  // afectan el ORDEN/agrupación visual de las demos de abajo — nunca las
  // oculta ni cambia su lógica de ejecución (runDemo no se toca).
  const [wizardPrefs, setWizardPrefs] = useState(() => readStoredPrefs())
  const [showWizard, setShowWizard] = useState(() => {
    try {
      return window.sessionStorage.getItem(WIZARD_DISMISSED_KEY) !== '1'
    } catch {
      return true
    }
  })

  const dismissWizard = () => {
    try {
      window.sessionStorage.setItem(WIZARD_DISMISSED_KEY, '1')
    } catch {
      // sessionStorage no disponible (modo privado, etc.) — no es crítico
    }
    setShowWizard(false)
  }

  const handleWizardComplete = (prefs) => {
    setWizardPrefs(prefs)
    try {
      window.sessionStorage.setItem(WIZARD_PREFS_KEY, JSON.stringify(prefs))
    } catch {
      // ignorar — el orden seguirá funcionando en memoria para esta sesión
    }
    dismissWizard()
  }

  const tierGroups = buildTierGroups(wizardPrefs?.route)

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

      {/* Wizard introductorio (una vez por sesión) */}
      {showWizard && (
        <LabsIntroWizard onComplete={handleWizardComplete} onSkip={dismissWizard} />
      )}

      {!showWizard && (
        <div className="mb-4">
          <button
            onClick={() => setShowWizard(true)}
            className="text-xs text-cyan-300 hover:text-cyan-200 underline underline-offset-2 cursor-pointer"
          >
            Cambiar preferencias
          </button>
        </div>
      )}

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

      {/* Demos — agrupadas por nivel sugerido (solo orden/visual, ninguna
          demo se oculta: las 16 siguen presentes y ejecutables siempre). */}
      <div className="space-y-6">
        {tierGroups.map((group) => (
          <div key={group.tier}>
            <h2 className="text-sm font-semibold text-gray-300 mb-3">{group.meta.label}</h2>
            <div className="space-y-4">
              {group.demos.map((demo) => (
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
                  {(() => {
                    const Animation = ANIMATIONS[demo.key]
                    const result = results[demo.key]
                    return Animation && result && !result.error ? <Animation result={result} /> : null
                  })()}
                  <ResultPanel result={results[demo.key]} />
                  {demo.key === 's3' && <S3Reference />}
                  {demo.key === 'ec2' && <Ec2Reference />}
                </div>
              ))}
            </div>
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
