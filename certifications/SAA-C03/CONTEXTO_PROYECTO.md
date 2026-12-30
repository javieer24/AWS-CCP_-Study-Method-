# AWS SAA-C03 — Study Method
> Última actualización: 2026-12-28

---

## Quién soy
- **Nombre:** Javier
- **Objetivo actual:** Aprobar **AWS Certified Solutions Architect – Associate (SAA-C03)**
- **Certificación previa:** CCP (CLF-C02) — ver [`../CCP/CONTEXTO_PROYECTO.md`](../CCP/CONTEXTO_PROYECTO.md)
- **Ruta completa:** CCP ✅ → SAA-C03 🟡 (en curso) → Developer Associate → CloudOps Engineer Associate → DevOps Engineer Professional → (Security Specialty / SAP-C03 a futuro)
- **Idioma:** Estudio en español, el examen viene en inglés
- **Fuentes de estudio:** Contenido comunitario + revisión de examen propio + preguntas generadas y verificadas por auditoría de expertos de dominio

---

## Pesos oficiales del examen (scored content)

**Security 30% · Resilience 26% · Performance 24% · Cost Optimization 20%**
(fuente: AWS exam guide oficial SAA-C03)

---

## Qué existe en esta carpeta

```
SAA-C03/
├── CONTEXTO_PROYECTO.md          ← este archivo
└── community-content/            ← contenido importado del repo de Thiago-code-lab
    ├── 01-Introduction-SAA-C03/  ... 31-Resources-and-Links/
    │   (cada módulo: README.md, cheatsheet.md, flashcards.md,
    │    questions.md, use-cases.md, lab.md, links.md)
    ├── 29-Practice-Exams-and-Questions/
    │   (mini-practice-exams-by-domain.md, final-review-saa-c03.md, error-log.md)
    ├── DOMAIN_STUDY_PATHS.md     ← rutas de estudio sugeridas por dominio
    ├── aws-saa-portal.html       ← portal HTML original del repo (referencia de UI)
    └── MODULE_TEMPLATE.md        ← plantilla que usan para cada módulo
```

**Fuente:** [Thiago-code-lab/aws-certified-solutions-architect-associate-brasil](https://github.com/Thiago-code-lab/aws-certified-solutions-architect-associate-brasil), rama `saa-c03-english`. Contenido copiado completo (214 archivos, 31 módulos + recursos) el 2026-11-18 para servir de base y luego depurar/fusionar con apuntes propios.

---

## Plan de trabajo con el contenido comunitario

El contenido de `community-content/` es la **materia prima**, no el producto final. Pasos:

1. **Auditar** cada módulo (son 31): comparar contra lo que viene en Udemy, marcar qué está
   completo, qué falta, qué contradice otras fuentes.
2. **Fusionar** con apuntes propios y preguntas de Udemy en un dataset propio
   (mismo patrón que CCP: `flashcards.json` / `preguntas.json` o el formato que use la app).
3. **Adaptar la app de estudio** (reutilizar el stack de CCP — HTML standalone o
   backend FastAPI + frontend React — en vez de construir desde cero) para servir
   flashcards + simulacro + repaso por dominio, igual que en CCP.
4. **Labs**: usar Floci (mismo emulador que CCP) para los labs que soporte; para lo que
   no soporte, usar el campo `lab.md` de cada módulo como guía teórica o AWS real free-tier.
5. Mantener **error-log** de preguntas falladas (el repo ya trae `error-log.md` como plantilla).

---

## Dominios/módulos cubiertos por el contenido comunitario (31 módulos)

Introducción, IAM & Security (+labs), EC2 Compute, Alta Disponibilidad y Escalabilidad,
S3 & Storage (+labs avanzados), VPC & Networking (+labs), Databases/RDS (+labs), DynamoDB,
Route53/CloudFront, Decoupling (SQS/SNS/EventBridge) (+labs), Containers (ECS/EKS/Fargate),
Serverless (Lambda/API Gateway), Data & Analytics, Machine Learning & AI, Monitoring
(CloudWatch/CloudTrail), Migration & Transfer, Disaster Recovery & BC, Organizations/
Governance/Costs, Advanced Networking & Hybrid Connectivity, Encryption/KMS/Secrets,
Well-Architected Framework, Real-World Use Cases, Hands-on Labs, Practice Exams & Questions,
Glossary, Resources & Links.

---

## Estado actual (2026-12-30)

**Certificación obtenida:** aprobada el 29 de diciembre de 2026 (vigencia hasta el 29 de diciembre de 2029). Siguiente etapa: CloudOps Engineer Associate, ver [`../CloudOps-Associate/CONTEXTO_PROYECTO.md`](../CloudOps-Associate/CONTEXTO_PROYECTO.md).

**App funcional completa, con backend+frontend+SSO+labs en vivo**, no solo contenido
estático. Resumen de lo construido:

- **Banco de contenido:** 331 preguntas (145 comunidad + 87 generadas por auditoría de
  expertos de dominio + 37 de revisión de examen real + 62 trampa/confusables de
  refuerzo) + 216 flashcards. Todo etiquetado por `source` para poder auditar procedencia.
  Soporta preguntas de selección múltiple (`Select TWO/THREE`).
- **Dos formas de usarlo:**
  - `aws-saa-study.html` — standalone, sin servidor, bilingüe EN/ES.
  - `backend/` (FastAPI, puerto 8001) + `frontend/` (React/Vite, puerto 5174) — misma
    arquitectura que CCP (JWT, aprobación de usuarios, rate limiting).
- **SSO entre CCP y SAA-C03:** `JWT_SECRET` compartido entre ambos backends + token
  viajando por URL (`?sso=`) al cambiar de app + auto-registro de usuario por correo.
  Documentado en [`../../docs/adr/002-sso-shared-jwt-secret.md`](../../docs/adr/002-sso-shared-jwt-secret.md)
  — incluye la advertencia de seguridad (solo válido para herramienta de un solo usuario).
- **Labs Floci en vivo** (no solo instructivos): 8 demos reales ejecutables desde la UI
  (`backend/floci_labs.py`) — S3, SQS FIFO, Kinesis, DynamoDB, Lambda, SNS (fan-out),
  IAM/STS, CloudFormation. Requiere Docker + `docker run ... floci/floci:latest` corriendo.
- **Punto de entrada único:** `http://localhost:3000` (portal, servido por
  `scripts/start-all.ps1`) — selector de certificación, antes de entrar a CCP o SAA-C03.
- **Material de refuerzo** en `community-content/reinforcement/`: 4 cheatsheets de
  decisión, labs honestos (qué corre en Floci vs. qué es solo conceptual), guía de
  razonamiento de escenarios, y `NOCHE-ANTES-DEL-EXAMEN.md` (chuleta condensada).
- **Herramienta de ingesta:** `backend/add_questions.py` — agrega preguntas nuevas
  (ej. de Udemy) a `content_data.py` y `aws-saa-study.html` en un solo paso, validando
  esquema y evitando que ambos archivos se desincronicen.
- **Tooling adicional (opcional, aditivo):** Docker Compose, Makefile, CI — ver sección
  "Herramientas de desarrollo adicionales" en el README raíz del repo.

## Próximos pasos

1. Revisar `community-content/reinforcement/NOCHE-ANTES-DEL-EXAMEN.md` antes del examen.
2. Las 37 preguntas `source: real-exam` están reformuladas desde el OCR de una revisión
   propia — pendiente parafrasear aún más el texto para alejarlo de la fuente original.
3. Incorporar preguntas adicionales de Udemy con `add_questions.py` conforme se reciban.
4. Replicar el pase de diseño (iconos SVG, tipografía Fira Sans/Code) en CCP también,
   una vez validado en SAA-C03.
