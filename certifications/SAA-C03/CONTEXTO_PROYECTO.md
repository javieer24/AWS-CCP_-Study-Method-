# AWS SAA-C03 — Study Method
> Última actualización: 2026-11-18

---

## Quién soy
- **Nombre:** Javier
- **Objetivo actual:** Aprobar **AWS Certified Solutions Architect – Associate (SAA-C03)**
- **Certificación previa:** CCP (CLF-C02) — ver [`../CCP/CONTEXTO_PROYECTO.md`](../CCP/CONTEXTO_PROYECTO.md)
- **Ruta completa:** CCP ✅ → SAA-C03 🟡 (en curso) → DevOps/SecOps → Developer Associate → Security Specialty
- **Idioma:** Estudio en español, el examen viene en inglés
- **Fuentes de estudio:** Preguntas y contenido de Udemy + contenido comunitario (ver abajo)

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

## Estado actual

**2026-11-18:** Restructuración del repo completa (multi-certificación) + import del
contenido comunitario de SAA-C03. Pendiente: auditoría módulo por módulo y fusión con
Udemy + construcción/adaptación de la app de estudio para SAA-C03.

---

## Próximos pasos

1. Revisar `community-content/DOMAIN_STUDY_PATHS.md` para el orden recomendado.
2. Auditar/fusionar módulos empezando por los de mayor peso: Security, Resilience,
   Performance, Cost.
3. Incorporar preguntas adicionales de Udemy a `aws-saa-study.html` conforme se vayan
   recibiendo, etiquetadas por fuente.
