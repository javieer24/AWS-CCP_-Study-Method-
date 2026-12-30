# AWS Study Method

Repositorio con el método de estudio y preparación para la ruta completa de
certificaciones AWS. Cada certificación vive en su propia carpeta bajo `certifications/`,
con su propio contenido (teoría, flashcards, preguntas, labs) y, cuando aplica, su propia
app de estudio.

## Ruta de certificaciones

Orden oficial AWS (AWS Certification Roadmap): Cloud Practitioner → Associate
(Solutions Architect / Developer / CloudOps Engineer, en cualquier orden entre sí) →
Professional (DevOps Engineer, requiere experiencia previa recomendada). Security
Specialty y Solutions Architect Professional son certificaciones adicionales fuera de
esa cadena lineal.

> Nota de vigencia (verificado 2026-11-18): **SOA-C02** (SysOps Administrator Associate)
> fue retirado y renombrado **SOA-C03 "AWS Certified CloudOps Engineer – Associate"**.
> **SAP-C02** fue retirado el 2026-11-16; **SAP-C03** es la versión vigente.

```mermaid
flowchart LR
    CCP["AWS Certified\nCloud Practitioner\nCLF-C02\n✅ Completado"]
    SAA["AWS Certified Solutions\nArchitect – Associate\nSAA-C03\n🟡 En curso"]
    DEV["AWS Certified\nDeveloper – Associate\nDVA-C02\n⏳ Pendiente"]
    CLOUDOPS["AWS Certified CloudOps\nEngineer – Associate\nSOA-C03\n⏳ Pendiente"]
    DEVOPS["AWS Certified DevOps\nEngineer – Professional\nDOP-C02\n⏳ Pendiente"]
    SEC["AWS Certified\nSecurity – Specialty\nSCS-C02\n⏳ Pendiente"]
    SAP["AWS Certified Solutions\nArchitect – Professional\nSAP-C03\n🔭 Meta a futuro"]

    CCP --> SAA
    SAA --> DEV
    DEV --> CLOUDOPS
    CLOUDOPS --> DEVOPS
    SAA -.-> SEC
    SAA -.-> SAP
```

| # | Certificación | Código | Estado | Carpeta |
|---|----------------|--------|--------|---------|
| 1 | AWS Certified Cloud Practitioner | CLF-C02 | ✅ Completado | [`certifications/CCP/`](certifications/CCP/) |
| 2 | AWS Certified Solutions Architect – Associate | SAA-C03 | ✅ Aprobada (29 dic 2026) | [`certifications/SAA-C03/`](certifications/SAA-C03/) |
| 3 | AWS Certified Developer – Associate | DVA-C02 | ⏳ Pendiente | [`certifications/Developer/`](certifications/Developer/) |
| 4 | AWS Certified CloudOps Engineer – Associate | SOA-C03 | 🟡 En curso (meta 20 mar 2027) | [`certifications/CloudOps-Associate/`](certifications/CloudOps-Associate/) |
| 5 | AWS Certified DevOps Engineer – Professional | DOP-C02 | ⏳ Pendiente | [`certifications/DevOps-Professional/`](certifications/DevOps-Professional/) |
| 6 | AWS Certified Security – Specialty | SCS-C02 | ⏳ Pendiente | [`certifications/Security-Specialty/`](certifications/Security-Specialty/) |
| 7 | AWS Certified Solutions Architect – Professional | SAP-C03 | 🔭 Meta a futuro | [`certifications/SAP-C03-Professional/`](certifications/SAP-C03-Professional/) |

Dominios/pesos oficiales por certificación en su propio `CONTEXTO_PROYECTO.md` —
varios están marcados como "no confirmados contra el exam guide PDF oficial" y deben
verificarse antes de usarse como referencia de estudio seria.

## Estructura del repositorio

```mermaid
flowchart TD
    ROOT["AWS-CCP_-Study-Method-/"]
    ROOT --> README["README.md"]
    ROOT --> CERTS["certifications/"]
    CERTS --> CCPD["CCP/\naws-ccp-study.html, backend/, frontend/,\nDocumentation/, labs-floci/"]
    CERTS --> SAAD["SAA-C03/\naws-saa-study.html, community-content/\n(31 módulos: README, cheatsheet,\nflashcards, questions, lab, links)"]
    CERTS --> DEVD["Developer/"]
    CERTS --> SYSD["CloudOps-Associate/"]
    CERTS --> DOPD["DevOps-Professional/"]
    CERTS --> SECD["Security-Specialty/"]
    CERTS --> SAPD["SAP-C03-Professional/"]
```

## Método de estudio (igual para cada certificación)

1. **Teoría** del servicio/dominio, con fuente citada (exam guide oficial de AWS,
   documentación de AWS, o repositorio comunitario identificado).
2. **Lab práctico** cuando sea posible, con [Floci](https://github.com/floci-io/floci)
   (emulador local de AWS vía Docker, sin necesidad de cuenta AWS) o AWS real en free tier
   cuando el servicio no esté soportado por Floci.
3. **Flashcards** y **preguntas de simulacro** con explicación, etiquetadas por fuente
   (comunidad / Udemy / generado) para poder auditarlas.
4. **Repaso dirigido** a los dominios con mayor peso oficial en el examen y a los puntos
   débiles detectados en simulacros.

### Floci — setup

```bash
docker run -d --name floci -p 4566:4566 \
  -v /var/run/docker.sock:/var/run/docker.sock -u root \
  floci/floci:latest

# AWS CLI apuntando al emulador local, sin cuenta real:
aws --endpoint-url=http://localhost:4566 <servicio> <comando>
# Credenciales dummy: aws_access_key_id=test / aws_secret_access_key=test / region=us-east-1
```

## Metodología de commits

Git lo maneja exclusivamente el autor del repositorio. Convención sugerida (no aplicada
automáticamente):

- **Conventional Commits** (`tipo(ámbito): descripción breve`):
  `feat`, `fix`, `docs`, `refactor`, `content`, `chore`.
  Ejemplos: `content(saa-c03): importar módulos de community-content`,
  `docs(readme): añadir diagramas de roadmap y estructura`,
  `fix(ccp): rotar credenciales expuestas en historial`.
- **Un commit por unidad lógica**: una importación de contenido, una corrección de
  seguridad, una actualización de app, por separado — no mezclar.
- **Ámbito = carpeta de certificación** (`ccp`, `saa-c03`, `developer`, etc.) cuando el
  cambio es específico de una, o `repo`/`readme` cuando es transversal.
- Antes de cada `push`: verificar que no haya secretos reales en los archivos nuevos
  (`git status`, revisar `.env*` contra `.gitignore`).

## Novedades recientes (SAA-C03, 2026-12-28)

- **331 preguntas + 216 flashcards**, incluyendo selección múltiple (`Select TWO/THREE`),
  etiquetadas por fuente (comunidad / examen real / generado-verificado).
- **SSO entre CCP y SAA-C03** (login único, cambio libre entre apps) — ver
  [`docs/adr/002-sso-shared-jwt-secret.md`](docs/adr/002-sso-shared-jwt-secret.md).
- **Labs Floci en vivo**: 8 demos ejecutables de verdad (no solo instructivos) — S3, SQS
  FIFO, Kinesis, DynamoDB, Lambda, SNS, IAM/STS, CloudFormation.
- **Portal como punto de entrada único**: `http://localhost:3000` (selector de
  certificación), servido por `scripts/start-all.ps1` junto con todo lo demás.
- Detalle completo en [`certifications/SAA-C03/CONTEXTO_PROYECTO.md`](certifications/SAA-C03/CONTEXTO_PROYECTO.md).

## Licencia y aviso

- **Código** (apps, scripts, portal, labs): [PolyForm Noncommercial 1.0.0](LICENSE). Uso
  educativo y sin fines de lucro. No es open source según la OSI.
- **Contenido de estudio propio** (preguntas, cheatsheets, guías, flashcards):
  [CC BY-NC-SA 4.0](LICENSE-CONTENT.md).
- **Contenido de terceros** (`community-content/`): MIT, con su aviso original.
- Este proyecto es independiente y **no está afiliado ni respaldado por Amazon Web Services**.
  Las marcas mencionadas pertenecen a sus dueños.
- Material de cursos de pago no forma parte del repositorio.

## Fuentes externas incorporadas

- **SAA-C03**: contenido de [Thiago-code-lab/aws-certified-solutions-architect-associate-brasil](https://github.com/Thiago-code-lab/aws-certified-solutions-architect-associate-brasil)
  (rama `saa-c03-english`), en `certifications/SAA-C03/community-content/`. Base de
  teoría/preguntas/flashcards, depurada y fusionada con contenido propio y de Udemy,
  cada ítem etiquetado por fuente en la app de estudio.
- **SAP-C03** (referencia a futuro): [SAP-C03 Study Lab](https://main.d1nblfu28z82xu.amplifyapp.com/#/drill),
  app independiente no afiliada a AWS — ver `certifications/SAP-C03-Professional/CONTEXTO_PROYECTO.md`.

## Herramientas de desarrollo adicionales (opcionales)

`scripts/start-all.ps1` / `scripts/stop-all.ps1` siguen siendo la vía **principal y
recomendada** para levantar el proyecto hoy — son las que están probadas contra el SSO
entre CCP/SAA-C03, los labs de Floci y el banco de preguntas. Lo siguiente es tooling
**nuevo, opcional y en paralelo**, pensado para más adelante (ej. arrancar en Linux/Mac,
o preferir todo en contenedores):

- **`docker-compose.yml`** (+ un `Dockerfile` por app): alternativa containerizada a
  `start-all.ps1`. Cada servicio lee su propio `backend/.env` existente vía `env_file`
  (no hay secretos inline en el compose). Floci sigue siendo un `docker run` aparte, no
  forma parte de este compose. Uso: `docker compose up` (o `make compose-up`).
  Validado con `docker compose config` — no se ejecutó `docker compose up` para no
  chocar con los puertos de los servidores de desarrollo ya corriendo.
- **`Makefile`**: wrappers simples (`make start` / `make stop` llaman a los scripts
  `.ps1` existentes, `make validate` corre un chequeo de sintaxis Python + build de
  ambos frontends sin dejar `dist/` commiteado, `make compose-up` / `make compose-down`
  para la vía de Docker Compose). `make` no viene instalado por defecto en Windows —
  ver el comentario al inicio del `Makefile` para instalarlo (Git Bash/WSL, Chocolatey
  o winget) o simplemente copiar el comando de la receta.
- **`.github/workflows/validate.yml`**: CI en GitHub que corre en cada push — chequeo de
  sintaxis Python de ambos backends, build de ambos frontends, y validación de JSON de
  `certs.config.json` y de `questions_incoming/*.json`. Solo tiene efecto una vez
  pusheado (el repo ya es público en GitHub); no corre nada localmente.
- **`docs/adr/`**: Architecture Decision Records — decisiones ya tomadas en el proyecto
  (estructura multi-certificación, SSO vía JWT compartido, Floci para labs), documentadas
  en formato corto contexto/decisión/consecuencias para no perder el porqué.
