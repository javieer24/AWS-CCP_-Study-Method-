# Arquitectura — AWS CCP Study App

> **PRIVADO** — no subir a git

## Stack tecnológico

| Capa | Tecnología | Versión |
|---|---|---|
| Frontend | React + Vite + Tailwind CSS | 18.3 / 5.3 / 3.4 |
| Backend | FastAPI + SQLite | Python 3.x |
| ORM | SQLAlchemy | 2.0.48 |
| Auth | JWT (python-jose) + bcrypt 4.3.0 | — |
| HTTP client | Axios | 1.7.2 |
| Router | React Router DOM | 6.24 |

---

## Estructura de directorios

```
aws certification/
├── .gitignore
├── README.md
├── backend/
│   ├── main.py          # Toda la API (endpoints + datos de contenido)
│   ├── models.py        # Modelos SQLAlchemy (User, AccessRequest)
│   ├── database.py      # Configuración SQLite + engine
│   ├── email_service.py # Envío de correos con Gmail SMTP
│   ├── .env             # Variables de entorno (NO en git)
│   ├── aws_study.db     # Base de datos SQLite (NO en git)
│   └── venv/            # Entorno virtual Python (NO en git)
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── index.css
│   │   ├── components/  # Componentes React
│   │   └── context/     # AuthContext
│   ├── .env.local        # Variables locales (NO en git)
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
└── docs/
    └── internal/        # Esta carpeta (NO en git)
```

---

## Flujo de autenticación

```
1. Usuario llena formulario → POST /auth/request-access
2. Admin recibe correo de notificación
3. Admin entra a /admin → ve lista de pendientes
4. Admin aprueba → define contraseña → POST /admin/approve/{id}
5. Usuario recibe correo con credenciales
6. Usuario hace login → POST /auth/login → recibe JWT
7. JWT se guarda en localStorage → se adjunta en cada request
8. Contenido protegido requiere JWT válido
```

---

## Endpoints de la API

### Públicos
| Método | Ruta | Descripción |
|---|---|---|
| GET | /health | Estado del servidor |
| POST | /auth/request-access | Solicitar acceso |
| POST | /auth/login | Login de usuario |

### Admin (requiere contraseña admin → JWT admin)
| Método | Ruta | Descripción |
|---|---|---|
| POST | /admin/login | Login de admin |
| GET | /admin/requests | Listar solicitudes pendientes |
| POST | /admin/approve/{id} | Aprobar solicitud (body: password) |
| POST | /admin/revoke/{id} | Revocar acceso |
| GET | /admin/users | Listar usuarios activos |
| GET | /admin/blocked | Listar usuarios bloqueados por rate limiting |
| POST | /admin/unblock/{user_id} | Desbloquear usuario bloqueado |

### Protegidos (requiere JWT usuario)
| Método | Ruta | Descripción |
|---|---|---|
| GET | /auth/me | Datos del usuario autenticado |
| GET | /content/quiz1 | Cuestionario 1 (10 preguntas) |
| GET | /content/quiz2 | Cuestionario 2 (10 preguntas) |
| GET | /content/simulator | Simulador de escenarios (12) |
| GET | /content/vsguide | Guía comparativa VS (10) |
| GET | /content/memocards | Memocartas (8) |

---

## Seguridad implementada

- **Rate limiting**: 3 intentos fallidos por usuario → bloqueo hasta que el admin lo desbloquee manualmente
- **JWT**: expira en 24 horas
- **bcrypt**: para hash de contraseñas de usuarios (bcrypt 4.3.0)
- **CORS**: solo permite el dominio del frontend configurado
- **MAX_USERS**: límite configurable de usuarios activos

---

## Bugs resueltos durante desarrollo

| Bug | Causa | Solución |
|---|---|---|
| SQLAlchemy crash en Python 3.14 | Incompatibilidad 2.0.30 + Python 3.14 | Actualizar a 2.0.48 |
| bcrypt crash al verificar password | Incompatibilidad passlib 1.7.4 + bcrypt 5.x | Bajar bcrypt a 4.3.0 |
| UnicodeEncodeError en Windows | Emojis en print() con encoding cp1252 | Reemplazar emojis por texto ASCII |

---

## Comandos para arrancar en local

**Terminal 1 — Backend** (puerto 8000):
```bash
cd backend
venv/Scripts/activate
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend** (puerto 5173):
```bash
cd frontend
npm run dev
```

URLs:
- App: http://localhost:5173
- API docs (Swagger): http://localhost:8000/docs
- Panel admin: http://localhost:5173/admin

---

## Despliegue en Render (pendiente)

1. Crear repo GitHub privado y subir código
2. **Backend**: Render Web Service → `cd backend && pip install -r requirements.txt && uvicorn main:app --host 0.0.0.0 --port $PORT`
3. **Frontend**: Render Static Site → Build: `npm run build`, Publish: `dist/`
4. Configurar variables de entorno en ambos servicios
5. Actualizar `FRONTEND_URL` en backend con la URL real de Render
