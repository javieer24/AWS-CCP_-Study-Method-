# 001 — Per-certification folder isolation

## Context
This repo covers a multi-year AWS certification path (CCP done, SAA-C03 active,
five more reserved). Each certification needs its own theory, flashcards,
question bank, and — for the active ones — its own FastAPI backend and
React/Vite frontend, each with distinct content and a separate SQLite DB.

## Decision
Each certification lives under `certifications/<id>/`, with its own
`backend/`, `frontend/`, `community-content/`, and standalone study HTML.
Port assignment is sequential and recorded centrally in `certs.config.json`
(`backendPort: 8000+n`, `frontendPort: 5173+n`), with a `status` field
(`active`/`pending`) so `scripts/start-all.ps1` only launches what exists.

## Consequences
Certifications are fully isolated — no shared backend code, no shared DB,
no risk of one cert's changes breaking another. The cost is some duplication
(each backend repeats auth/email/DB boilerplate), accepted as a fair trade
for isolation and for `pending` folders being cheap to reserve ahead of time
without needing any app code yet.
