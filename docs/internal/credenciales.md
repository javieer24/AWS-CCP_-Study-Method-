# Credenciales internas — AWS CCP Study App

> **PRIVADO** — no subir a git (ignorado por .gitignore)

## Admin

| Campo | Valor |
|---|---|
| URL panel | http://localhost:5173/admin |
| Contraseña | `admin123` |

> En producción: cambiar por variable de entorno `ADMIN_PASSWORD` en Render.

---

## Usuarios de prueba (DB local)

| Nombre | Email | Contraseña | Estado |
|---|---|---|---|
| Javier Test | test@ejemplo.com | Test1234 | revocado |
| Maria Lopez | maria@test.com | Maria1234 | activo |

> Para resetear: borrar `backend/aws_study.db` y reiniciar el servidor (se recrea sola).

---

## Configuración Gmail (para correos reales)

1. Activar verificación en 2 pasos en la cuenta Google del admin
2. Ir a: **Cuenta Google → Seguridad → Contraseñas de aplicaciones**
3. Generar App Password para "AWS CCP Study"
4. Pegar en `backend/.env`:

```env
GMAIL_USER=tu_correo@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```

---

## Variables de entorno requeridas en producción (Render)

### Backend (Web Service)
```env
ADMIN_PASSWORD=contraseña_segura
JWT_SECRET=cadena_aleatoria_larga
GMAIL_USER=tu_correo@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
FRONTEND_URL=https://tu-frontend.onrender.com
MAX_USERS=10
```

### Frontend (Static Site)
```env
VITE_API_URL=https://tu-backend.onrender.com
```
