# AWS Study Method — Ruta de certificaciones de Javier

Repositorio único con el método de estudio para la ruta completa de certificaciones AWS.
Cada certificación vive en su propia carpeta bajo `certifications/`, con su propio
contenido (teoría, flashcards, preguntas, labs) y, cuando aplica, su propia app de estudio.

## Ruta de certificaciones

| # | Certificación | Estado | Carpeta |
|---|----------------|--------|---------|
| 1 | AWS Certified Cloud Practitioner (CLF-C02) | ✅ Completado (app funcional) | [`certifications/CCP/`](certifications/CCP/) |
| 2 | AWS Certified Solutions Architect – Associate (SAA-C03) | 🟡 En curso | [`certifications/SAA-C03/`](certifications/SAA-C03/) |
| 3 | AWS Certified DevOps Engineer / SysOps (según se decida) | ⏳ Pendiente | `certifications/DevOps-SecOps/` |
| 4 | AWS Certified Developer – Associate | ⏳ Pendiente | `certifications/Developer/` |
| 5 | AWS Certified Security – Specialty | ⏳ Pendiente | `certifications/Security-Specialty/` |

Ver el contexto detallado de cada certificación en el `CONTEXTO_PROYECTO.md` de su propia carpeta.

## Método de trabajo (igual para cada certificación)

1. **Teoría** del servicio/dominio (propia + fuentes externas de calidad).
2. **Lab práctico** cuando sea posible (Floci / emulador local de AWS, o AWS real en free tier).
3. **Flashcards** y **preguntas de simulacro** con explicación.
4. **Repaso por dominios débiles** antes del examen real.
5. Actualizar el `CONTEXTO_PROYECTO.md` de la certificación en curso al cerrar cada sesión.

## Herramientas compartidas

- **Floci**: emulador de AWS en Docker para labs locales sin costo (ver contexto de CCP para el setup, es reutilizable para cualquier certificación).
- El stack de app (backend FastAPI + frontend React/Vite, o la versión HTML standalone) usado en CCP es la plantilla de referencia para construir la app de cada nueva certificación — se adapta, no se reinventa desde cero.

## Fuentes externas incorporadas

- **SAA-C03**: contenido comunitario de [Thiago-code-lab/aws-certified-solutions-architect-associate-brasil](https://github.com/Thiago-code-lab/aws-certified-solutions-architect-associate-brasil) (rama `saa-c03-english`), copiado en `certifications/SAA-C03/community-content/`. Se usa como base de teoría/preguntas/flashcards a depurar y fusionar con apuntes propios y preguntas de Udemy.
