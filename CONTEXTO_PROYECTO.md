# Contexto del Proyecto — AWS CCP Study App
> Documento para retomar el trabajo en nueva sesión de Claude Code.
> Última actualización: 2026-05-14

---

## Quién soy
- **Nombre:** Javier
- **Objetivo:** Aprobar el examen **AWS Certified Cloud Practitioner (CLF-C02)**
- **Intentos previos:** 2 (639/1000 y 657/1000). Meta: **700+ puntos** (ideal 780-800)
- **Dominios débiles (ROJO):** D1 Conceptos de la Nube (24%) y D2 Seguridad (30%)
- **Dominios OK:** D3 Tecnología (34%) y D4 Facturación (12%) — solo mantener
- **Idioma:** Estudio en español, el examen viene en inglés

---

## Qué existe en este directorio

```
aws certification/
├── aws-ccp-study.html          ← APP PRINCIPAL (doble clic para abrir)
│                                  React+Tailwind via CDN, sin servidor
│                                  77 flashcards + 104 preguntas simulacro
│                                  9 secciones repaso rápido + dashboard progreso
├── CONTEXTO_PROYECTO.md        ← este archivo
├── backend/                    ← FastAPI+SQLite (ya funcional, puerto 8000)
├── frontend/                   ← React+Vite+Tailwind (puerto 5173)
├── Documentation/              ← 5 PDFs Tutorials Dojo + guía AWS_CCP_GUIA_TOTAL_v4.pdf
├── README.md
└── stack-ccp.yaml              ← CloudFormation template de ejemplo
```

---

## Herramienta clave: Floci (emulador AWS local)

**Floci** es un emulador de AWS que corre en Docker localmente. Permite hacer labs reales sin gastar dinero en AWS.

```bash
# Iniciar Floci (requiere Docker Desktop corriendo)
docker run -d -p 4566:4566 -v /var/run/docker.sock:/var/run/docker.sock --name floci floci/floci:latest

# Verificar que está corriendo
docker ps --filter "name=floci"

# Todos los comandos AWS van con este flag:
aws --endpoint-url=http://localhost:4566 <servicio> <comando>

# Credenciales (van en ~/.aws/credentials o como variables de entorno)
# aws_access_key_id=test
# aws_secret_access_key=test
# region=us-east-1
```

**Servicios NO soportados en Floci:** NACLs, CloudTrail, GuardDuty, Inspector, Macie,
CloudFront (limitado), Budgets, Snapshots, Organizations, Security Hub, Control Tower.
Para esos, hacemos lab simulado con servicios equivalentes (IAM, EventBridge, etc.).

---

## Lo que se ha construido hasta ahora

### 69 servicios AWS cubiertos con teoría + labs

**D1 — Conceptos:**
Responsabilidad Compartida, Beneficios Cloud, IaaS/PaaS/SaaS, Well-Architected (6 pilares),
CAF (6 perspectivas), 7R Migraciones, Snow Family, CloudFormation, CDK, Beanstalk

**D2 — Seguridad:**
IAM, KMS, CloudHSM, Cognito, SG vs NACLs, GuardDuty, Inspector, Macie, Shield, WAF,
CloudTrail, Config, Secrets Manager, SSM, Organizations + SCPs, IAM Access Analyzer,
Network Firewall, ACM (básico), **Control Tower** ✅, **Security Hub** ✅

**D3 — Tecnología:**
EC2 (todos los tipos y opciones de compra), S3 (todas las clases), EBS, EFS, FSx,
Storage Gateway, DataSync, RDS, Aurora, DynamoDB, ElastiCache, Redshift,
VPC, Route53, CloudFront, ALB/NLB, IGW/NAT, VPN, Direct Connect, Transit Gateway,
Lambda, ECS, Fargate, SQS, SNS, Kinesis, EventBridge, Step Functions,
Rekognition, Textract, Comprehend, Transcribe, Polly, Lex, Translate,
SageMaker, Forecast, Personalize, Athena, Glue, QuickSight, Lake Formation,
CodePipeline, CodeBuild, CodeDeploy, CloudWatch, Trusted Advisor, Health Dashboard

**D4 — Facturación:**
Pricing Calculator, Cost Explorer, Budgets, Trusted Advisor, Organizations/Billing,
Planes de soporte (Basic→Developer→Business→Enterprise On-Ramp→Enterprise),
Free Tier (3 tipos), RAM, Service Catalog, STS, Control Tower (también D4)

---

## Estado actual del trabajo — TODOS LOS SERVICIOS COMPLETADOS ✅

**Completado el 2026-05-14.** Los 17 servicios fueron cubiertos con teoría + labs + flashcards + preguntas simulacro.

| # | Servicio | Estado |
|---|----------|--------|
| ~~1~~ | ~~AWS Control Tower~~ | ~~✅ Completado~~ |
| ~~2~~ | ~~AWS Security Hub~~ | ~~✅ Completado~~ |
| ~~3~~ | ~~Amazon OpenSearch~~ | ~~✅ Completado~~ |
| ~~4~~ | ~~Amazon EMR~~ | ~~✅ Completado~~ |
| ~~5~~ | ~~AWS DMS~~ | ~~✅ Completado~~ |
| ~~6~~ | ~~Amazon MQ~~ | ~~✅ Completado~~ |
| ~~7~~ | ~~AWS IoT Core~~ | ~~✅ Completado~~ |
| ~~8~~ | ~~Amazon SES~~ | ~~✅ Completado~~ |
| ~~9~~ | ~~ACM~~ | ~~✅ Completado~~ |
| ~~10~~ | ~~AWS Global Accelerator~~ | ~~✅ Completado~~ |
| ~~11~~ | ~~AWS Migration Hub~~ | ~~✅ Completado~~ |
| ~~12~~ | ~~AWS Artifact~~ | ~~✅ Completado~~ |
| ~~13~~ | ~~Amazon Lightsail~~ | ~~✅ Completado~~ |
| ~~14~~ | ~~AWS Outposts~~ | ~~✅ Completado~~ |
| ~~15~~ | ~~Amazon Connect~~ | ~~✅ Completado~~ |
| ~~16~~ | ~~Amazon WorkSpaces~~ | ~~✅ Completado~~ |
| ~~17~~ | ~~AWS Wavelength / Local Zones~~ | ~~✅ Completado~~ |

**Siguiente fase: construir App Flask** (ver sección "Plan a futuro")

---

## Lo que aprendimos en la última sesión (2026-05-14)

### AWS Control Tower
- Automatiza entorno multi-cuenta con **Landing Zone**
- Crea 3 cuentas automáticamente: Management, Log Archive, Audit
- **Guardrails Preventivos** (via SCP) = bloquean antes de ocurrir
- **Guardrails Detectivos** (via Config) = alertan después
- Mandatory = no se puede desactivar | Elective = opcional
- **Account Factory** = plantilla para crear cuentas nuevas ya configuradas
- Distinción examen: "configurar automáticamente multi-cuenta" → Control Tower; "solo agrupar" → Organizations

### AWS Security Hub
- Agrega hallazgos de: GuardDuty + Inspector + Macie + Config + Firewall Manager + Partners
- Normaliza todo en formato **ASFF** (Amazon Security Finding Format)
- Da un **Security Score 0-100%**
- Verifica cumplimiento: **CIS Benchmark, PCI DSS, FSBP, NIST 800-53**
- Auto-remediación via **EventBridge** → Lambda
- Distinción examen: "panel único", "centralizado", "CIS Benchmark", "puntaje seguridad" → Security Hub

---

## Plan a futuro — App Flask

Una vez cubiertos los 15 servicios restantes, se construirá una **app Flask** completa:

**Por qué migrar de HTML a Flask:**
El archivo `aws-ccp-study.html` carga React/Tailwind desde CDN (unpkg.com) — riesgo
post-ataque npm "Mini Shai-Hulud" del 11-mayo-2026. La app Flask usará archivos
JS/CSS locales, cero dependencias externas en runtime.

**Stack nuevo:**
- **Backend:** Flask (Python)
- **Frontend:** Alpine.js + HTMX + Tailwind CSS (archivos locales, sin CDN)

**Estructura planeada:**
```
aws-certification/
├── app.py
├── static/
│   ├── js/alpine.min.js
│   ├── js/htmx.min.js
│   └── css/tailwind.min.css
├── templates/
│   ├── base.html
│   ├── flashcards.html
│   ├── simulacro.html
│   ├── repaso.html
│   └── servicios/          ← una página por cada servicio AWS
└── data/
    ├── flashcards.json
    └── preguntas.json
```

**Características de la app Flask:**
- Todos los servicios AWS con explicaciones detalladas
- Demos en tiempo real conectando con Floci (emulador local)
- Sin CDN — 100% archivos locales
- Mismas funcionalidades que el HTML: flashcards, simulacro, repaso, dashboard

---

## Recursos Floci creados (acumulado)

```bash
# S3
aws --endpoint-url=http://localhost:4566 s3 ls
# Buckets: mi-primer-bucket-ccp, bucket-produccion-ccp, bucket-backups-ccp,
#          bucket-archivos-historicos-ccp, cloudformation-ccp-bucket

# DynamoDB
# Tablas: productos-ccp, cloudformation-tabla-ccp

# Lambda
# Funciones: listar-buckets, procesar-pedidos

# SQS / SNS
# Cola: cola-pedidos-ccp
# Topics: notificaciones-pedidos, security-hub-alertas-criticas, security-hub-alertas-medias

# VPC / Red
# VPC: vpc-55508330
# Subnets: subnet-026f8b10 (pública), subnet-b1d822b4 (privada)
# IGW: igw-a37627cc | SG: sg-d6174abbd77acf060
# ALB: alb-web-ccp | ASG: asg-web-ccp

# DNS / Seguridad
# Route53: zona javiercloud.com (ZE0B1CNGHI9V12Z)
# KMS: alias/clave-datos-sensibles (3c0e3edc-c62b-45fa-891c-2243957972a4)
# Cognito: us-east-1_edee0eaae

# IAM
# Usuario: javier-dev | Grupo: desarrolladores | Rol: rol-lambda-s3
# Groups (simulan OUs): OU-Produccion, OU-Sandbox
# Policies (simulan SCPs): CT-Guardrail-ProtegerCloudTrail,
#                          CT-Guardrail-RootRequiereMFA,
#                          CT-Guardrail-RegionesAprobadas

# EventBridge
# Bus: security-hub-findings
# Reglas: SecurityHub-GuardDuty-Critico, SecurityHub-Inspector-Vulnerable,
#         SecurityHub-Macie-DatosSensibles

# Otros
# Kinesis: stream-eventos-ccp
# CloudFormation Stack: stack-estudio-ccp
# CloudWatch Alarm: alarma-errores-criticos
```

---

## Cómo retomar esta sesión

1. Abrir Docker Desktop y asegurarse que Floci esté corriendo
2. Verificar: `docker ps --filter "name=floci"` → debe decir "healthy"
3. Abrir `aws-ccp-study.html` en el navegador para repasar flashcards/simulacro
4. Decirle a Claude: **"Todos los servicios están cubiertos. ¿Empezamos la app Flask?"**

**Estado de la app:**
- 112 flashcards (ids 1–112) cubriendo D1, D2, D3, D4
- 160 preguntas simulacro (ids 1–160) con explicaciones
- 9 secciones de repaso rápido actualizadas con todos los servicios

---

## Contexto para Claude en nueva sesión

> Si eres Claude y estás leyendo esto: Este es el proyecto de estudio de Javier para el
> examen AWS CCP (CLF-C02). Lleva 2 intentos fallidos (639 y 657 puntos, necesita 700).
>
> El método de trabajo es: teoría del servicio → lab en Floci → añadir flashcards y
> preguntas al archivo `aws-ccp-study.html` → actualizar memoria.
>
> Hemos cubierto 69 servicios. Faltan 15. Estamos empezando por los más difíciles.
> Los últimos cubiertos fueron Control Tower y Security Hub (2026-05-14).
>
> El siguiente paso es cubrir los 15 restantes y luego construir una app Flask.
> Javier estudia en español. Es desarrollador con conocimientos técnicos.
> Docker/Floci ya está configurado. Todo el contexto técnico está en este archivo.
