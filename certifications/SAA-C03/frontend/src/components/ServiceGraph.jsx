// ServiceGraph.jsx — Diagrama SVG simple (nodos + flechas) para preguntas
// multi-servicio. Sin dependencias nuevas: SVG inline puro, acento AWS-orange.
// Se usa opcionalmente desde Quiz.jsx cuando la pregunta trae `serviceGraph`.

import React from 'react'

// Layout horizontal simple: coloca los nodos en una fila, espaciados segun
// el ancho disponible. Pensado para 2-4 nodos (lo tipico en estos POC).
export default function ServiceGraph({ nodes, edges }) {
  if (!nodes || nodes.length === 0) return null

  const boxW = 120
  const boxH = 48
  const gapX = 70
  const padding = 20
  const width = nodes.length * boxW + (nodes.length - 1) * gapX + padding * 2
  const height = boxH + padding * 2 + 20 // espacio extra para etiquetas de las flechas

  const positions = nodes.map((_, idx) => ({
    x: padding + idx * (boxW + gapX),
    y: padding + 10,
  }))

  const posById = {}
  nodes.forEach((n, idx) => { posById[n.id] = positions[idx] })

  return (
    <div className="mt-3 bg-gray-800/60 border border-gray-700 rounded-xl p-3 overflow-x-auto">
      <svg
        viewBox={`0 0 ${width} ${height}`}
        width="100%"
        style={{ minWidth: `${Math.min(width, 640)}px`, maxWidth: '100%' }}
        height={height}
        role="img"
        aria-label="Diagrama de relacion entre servicios"
      >
        <defs>
          <marker
            id="sg-arrow"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#fb923c" />
          </marker>
        </defs>

        {/* Flechas entre nodos */}
        {(edges || []).map((edge, i) => {
          const from = posById[edge.from]
          const to = posById[edge.to]
          if (!from || !to) return null
          const x1 = from.x + boxW
          const y1 = from.y + boxH / 2
          const x2 = to.x
          const y2 = to.y + boxH / 2
          const midX = (x1 + x2) / 2
          const midY = Math.min(y1, y2) - 10

          return (
            <g key={i}>
              <line
                x1={x1} y1={y1} x2={x2} y2={y2}
                stroke="#fb923c"
                strokeWidth="2"
                markerEnd="url(#sg-arrow)"
              />
              {edge.label && (
                <text
                  x={midX}
                  y={midY}
                  textAnchor="middle"
                  fontSize="10"
                  fill="#d1d5db"
                >
                  {edge.label}
                </text>
              )}
            </g>
          )
        })}

        {/* Cajas de servicios */}
        {nodes.map((node, idx) => {
          const pos = positions[idx]
          return (
            <g key={node.id}>
              <rect
                x={pos.x}
                y={pos.y}
                width={boxW}
                height={boxH}
                rx="10"
                fill="#1f2937"
                stroke="#fb923c"
                strokeWidth="1.5"
              />
              <text
                x={pos.x + boxW / 2}
                y={pos.y + boxH / 2 + 4}
                textAnchor="middle"
                fontSize="12"
                fontWeight="600"
                fill="#f3f4f6"
              >
                {node.label}
              </text>
            </g>
          )
        })}
      </svg>
    </div>
  )
}
