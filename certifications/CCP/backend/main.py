# main.py — Servidor principal FastAPI con todos los endpoints

import io
import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from database import engine, get_db, Base
from models import AccessRequest, User, LoginAttempt
from auth import hash_password, verify_password, create_access_token, decode_token
from email_service import notify_admin_new_request, notify_user_approved
from content_data import QUIZ1_DATA, QUIZ2_DATA, VSGUIDE_DATA, MEMOCARDS_DATA, SIMULATOR_DATA

load_dotenv()

# ─── Inicialización ──────────────────────────────────────────────────────────

# Crear todas las tablas en la base de datos al iniciar
Base.metadata.create_all(bind=engine)

# Migración automática: agregar columnas nuevas a users si no existen
from sqlalchemy import text as _sql_text
with engine.connect() as _conn:
    for _col, _ddl in [
        ("failed_attempts", "ALTER TABLE users ADD COLUMN failed_attempts INTEGER DEFAULT 0"),
        ("blocked_until",   "ALTER TABLE users ADD COLUMN blocked_until DATETIME"),
    ]:
        try:
            _conn.execute(_sql_text(_ddl))
            _conn.commit()
        except Exception:
            pass  # La columna ya existe

app = FastAPI(
    title="AWS CCP Study API",
    description="Backend para la plataforma de estudio AWS Cloud Practitioner",
    version="1.0.0"
)

# ─── CORS ────────────────────────────────────────────────────────────────────

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:4173",
        FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Configuración ───────────────────────────────────────────────────────────

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
MAX_USERS = int(os.getenv("MAX_USERS", "5"))
MAX_LOGIN_ATTEMPTS = 3      # Intentos fallidos antes de bloquear al usuario
BLOCK_MINUTES = 15          # Minutos de bloqueo tras exceder intentos

# ─── Esquemas Pydantic ───────────────────────────────────────────────────────

class RequestAccessSchema(BaseModel):
    name: str
    email: EmailStr

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

class AdminLoginSchema(BaseModel):
    password: str

class ApproveUserSchema(BaseModel):
    password: str  # Contraseña que el admin define para el usuario

# ─── Seguridad HTTP Bearer ───────────────────────────────────────────────────

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Dependencia: valida JWT y retorna el usuario autenticado."""
    token = credentials.credentials
    payload = decode_token(token)

    if not payload or payload.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalido o expirado"
        )

    email = payload.get("email")
    user = None
    if email:
        # SSO entre apps: ambos backends comparten JWT_SECRET, por lo que un token
        # válido emitido por la app hermana (CCP/SAA-C03) también es válido aquí.
        # Se busca por email (identificador estable entre ambas apps) en vez de por
        # id local, ya que los ids autoincrementales no se corresponden entre apps.
        user = db.query(User).filter(User.email == email).first()
        if not user:
            # Auto-aprovisionamiento SSO: no existe usuario local con este email, pero
            # el token es válido (firmado con el mismo secreto compartido), lo cual ya
            # demuestra una sesión legítima en la app hermana. Se crea el usuario local
            # activo, sin pasar por el flujo de solicitud/aprobación de acceso, con una
            # contraseña aleatoria inutilizable (solo se accede vía SSO, nunca con esa
            # contraseña). Esto es seguro únicamente porque es una herramienta personal
            # de un solo usuario — nunca debe hacerse así en una app multiusuario real.
            user = User(
                name=email.split("@")[0],
                email=email,
                hashed_password=hash_password(os.urandom(32).hex()),
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
    else:
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o acceso revocado"
        )
    return user

def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Dependencia: valida JWT de administrador."""
    token = credentials.credentials
    payload = decode_token(token)

    if not payload or not payload.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Acceso de administrador requerido"
        )
    return payload

# ─── Rate Limiting ───────────────────────────────────────────────────────────

def check_rate_limit(ip: str, db: Session):
    """Verifica si la IP esta bloqueada por exceso de intentos (usuarios desconocidos)."""
    now = datetime.utcnow()
    record = db.query(LoginAttempt).filter(LoginAttempt.ip_address == ip).first()
    if record and record.blocked_until and record.blocked_until > now:
        remaining = int((record.blocked_until - now).total_seconds() / 60) + 1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Demasiados intentos fallidos. Espera {remaining} minutos."
        )

def register_ip_attempt(ip: str, db: Session):
    """Registra intento fallido por IP (para emails desconocidos)."""
    now = datetime.utcnow()
    record = db.query(LoginAttempt).filter(LoginAttempt.ip_address == ip).first()
    if not record:
        record = LoginAttempt(ip_address=ip, attempts=1, last_attempt=now)
        db.add(record)
    else:
        record.attempts += 1
        record.last_attempt = now
        if record.attempts >= MAX_LOGIN_ATTEMPTS:
            record.blocked_until = now + timedelta(minutes=BLOCK_MINUTES)
    db.commit()

def register_user_failed_attempt(user: User, db: Session):
    """
    Registra intento fallido en el usuario.
    Al llegar a MAX_LOGIN_ATTEMPTS lo bloquea por BLOCK_MINUTES.
    """
    now = datetime.utcnow()
    user.failed_attempts = (user.failed_attempts or 0) + 1
    if user.failed_attempts >= MAX_LOGIN_ATTEMPTS:
        user.blocked_until = now + timedelta(minutes=BLOCK_MINUTES)
    db.commit()

def clear_user_attempts(user: User, db: Session):
    """Limpia intentos fallidos del usuario tras login exitoso."""
    user.failed_attempts = 0
    user.blocked_until = None
    db.commit()

def clear_ip_attempts(ip: str, db: Session):
    """Limpia intentos fallidos de IP tras login exitoso."""
    record = db.query(LoginAttempt).filter(LoginAttempt.ip_address == ip).first()
    if record:
        record.attempts = 0
        record.blocked_until = None
        db.commit()

# ─── Endpoints de salud ──────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    """Endpoint de salud sin autenticacion. Usado por Render para verificar el servicio."""
    return {"status": "ok", "message": "AWS CCP Study API funcionando correctamente"}

# ─── Endpoints de autenticación ──────────────────────────────────────────────

@app.post("/auth/request-access")
async def request_access(data: RequestAccessSchema, db: Session = Depends(get_db)):
    """
    Guarda una solicitud de acceso pendiente y notifica al administrador.
    Verifica que no se haya superado el limite de usuarios aprobados.
    """
    # Verificar si el correo ya tiene una solicitud o cuenta
    existing_request = db.query(AccessRequest).filter(
        AccessRequest.email == data.email
    ).first()
    existing_user = db.query(User).filter(User.email == data.email).first()

    if existing_user and existing_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este correo ya tiene acceso activo. Inicia sesion directamente."
        )

    if existing_request and existing_request.status == "PENDIENTE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya tienes una solicitud pendiente. El admin la revisara pronto."
        )

    # Verificar limite de usuarios activos
    active_users = db.query(User).filter(User.is_active == True).count()
    if active_users >= MAX_USERS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Se ha alcanzado el limite de {MAX_USERS} usuarios. Has quedado en lista de espera."
        )

    # Crear la solicitud
    if existing_request:
        # Si existe pero fue rechazada, actualizar a pendiente
        existing_request.status = "PENDIENTE"
        existing_request.created_at = datetime.utcnow()
        existing_request.name = data.name
    else:
        new_request = AccessRequest(name=data.name, email=data.email)
        db.add(new_request)

    db.commit()

    # Notificar al administrador de forma asincrona
    fecha = datetime.utcnow().strftime("%d/%m/%Y %H:%M UTC")
    await notify_admin_new_request(data.name, data.email, fecha)

    return {"message": "Solicitud enviada correctamente. El admin revisara tu solicitud y recibiras un correo cuando sea aprobada."}


@app.post("/auth/login")
async def login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """
    Autentica al usuario con correo y contrasena.
    Rate limiting por usuario (3 intentos) y por IP (para emails desconocidos).
    """
    client_ip = request.client.host
    now = datetime.utcnow()

    # Buscar usuario por email
    user = db.query(User).filter(User.email == data.email).first()

    if user:
        # Email conocido: verificar bloqueo por usuario (ignora IP)
        if user.blocked_until and user.blocked_until > now:
            remaining = int((user.blocked_until - now).total_seconds() / 60) + 1
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Cuenta bloqueada por {remaining} minuto(s) por demasiados intentos fallidos. Contacta al administrador."
            )

        # Verificar contrasena
        if not verify_password(data.password, user.hashed_password):
            register_user_failed_attempt(user, db)
            attempts_left = max(0, MAX_LOGIN_ATTEMPTS - (user.failed_attempts or 0))
            if (user.failed_attempts or 0) >= MAX_LOGIN_ATTEMPTS:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Cuenta bloqueada por {BLOCK_MINUTES} minutos por demasiados intentos fallidos. Contacta al administrador."
                )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Correo o contrasena incorrectos. Intentos restantes: {attempts_left}."
            )
    else:
        # Email desconocido: rate limiting por IP
        check_rate_limit(client_ip, db)
        if not verify_password("", ""):  # nunca es True, solo para mantener tiempo constante
            pass
        register_ip_attempt(client_ip, db)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contrasena incorrectos."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu acceso ha sido revocado. Contacta al administrador."
        )

    # Login exitoso: limpiar intentos y actualizar ultimo acceso
    clear_user_attempts(user, db)
    clear_ip_attempts(client_ip, db)
    user.last_login = now
    db.commit()

    # Generar token JWT
    token = create_access_token({"sub": str(user.id), "email": user.email})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }


@app.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user)):
    """Retorna los datos del usuario autenticado actual."""
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "last_login": current_user.last_login
    }

# ─── Endpoints del administrador ─────────────────────────────────────────────

@app.post("/admin/login")
def admin_login(data: AdminLoginSchema):
    """
    Autenticacion del administrador con contrasena definida en .env.
    No usa base de datos, la contrasena viene directamente del .env.
    """
    if data.password != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Contrasena de administrador incorrecta"
        )

    token = create_access_token({"sub": "admin", "role": "admin"}, is_admin=True)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/admin/requests")
def get_pending_requests(
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Retorna todas las solicitudes pendientes de aprobacion."""
    requests = db.query(AccessRequest).filter(
        AccessRequest.status == "PENDIENTE"
    ).order_by(AccessRequest.created_at.desc()).all()

    return [
        {
            "id": r.id,
            "name": r.name,
            "email": r.email,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in requests
    ]


@app.post("/admin/approve/{request_id}")
async def approve_user(
    request_id: int,
    data: ApproveUserSchema,
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Aprueba una solicitud de acceso y crea la cuenta del usuario.
    El admin define la contrasena del nuevo usuario.
    Envia correo de notificacion al usuario aprobado.
    """
    # Verificar limite de usuarios activos
    active_users = db.query(User).filter(User.is_active == True).count()
    if active_users >= MAX_USERS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"No se puede aprobar: limite de {MAX_USERS} usuarios alcanzado"
        )

    # Buscar la solicitud
    request = db.query(AccessRequest).filter(AccessRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    if request.status != "PENDIENTE":
        raise HTTPException(status_code=400, detail="Esta solicitud ya fue procesada")

    # Verificar que no exista ya el usuario
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        existing.is_active = True
        existing.hashed_password = hash_password(data.password)
    else:
        # Crear el nuevo usuario
        new_user = User(
            name=request.name,
            email=request.email,
            hashed_password=hash_password(data.password)
        )
        db.add(new_user)

    # Actualizar el estado de la solicitud
    request.status = "APROBADO"
    request.approved_at = datetime.utcnow()
    db.commit()

    # Notificar al usuario por correo
    await notify_user_approved(request.name, request.email, data.password)

    return {"message": f"Usuario {request.name} aprobado correctamente"}


@app.post("/admin/revoke/{user_id}")
def revoke_user(
    user_id: int,
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Revoca el acceso de un usuario. El usuario ya no podra iniciar sesion."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    user.is_active = False
    db.commit()

    return {"message": f"Acceso de {user.name} revocado correctamente"}


@app.get("/admin/blocked")
def get_blocked_users(
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Retorna usuarios bloqueados por intentos fallidos (pendientes de revision del admin)."""
    now = datetime.utcnow()
    users = db.query(User).filter(
        User.failed_attempts >= MAX_LOGIN_ATTEMPTS
    ).order_by(User.blocked_until.desc()).all()

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "failed_attempts": u.failed_attempts or 0,
            "blocked_until": u.blocked_until.isoformat() if u.blocked_until else None,
            "is_still_blocked": bool(u.blocked_until and u.blocked_until > now),
        }
        for u in users
    ]


@app.post("/admin/unblock/{user_id}")
def unblock_user(
    user_id: int,
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Desbloquea a un usuario y resetea sus intentos fallidos."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    user.failed_attempts = 0
    user.blocked_until = None
    db.commit()

    return {"message": f"Usuario {user.name} desbloqueado correctamente"}


@app.post("/admin/dismiss-block/{user_id}")
def dismiss_block(
    user_id: int,
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Mantiene el bloqueo pero descarta la alerta (ya fue revisada por el admin)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Resetear intentos para que no aparezca mas en /admin/blocked
    # pero mantener blocked_until si todavia esta vigente
    user.failed_attempts = 0
    db.commit()

    return {"message": f"Alerta de {user.name} descartada. El bloqueo se mantiene hasta que expire."}


@app.get("/admin/users")
def get_approved_users(
    _admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Retorna todos los usuarios aprobados con su ultimo acceso."""
    users = db.query(User).order_by(User.created_at.desc()).all()

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
            "last_login": u.last_login.isoformat() if u.last_login else None
        }
        for u in users
    ]

# ─── Endpoints de contenido (requieren JWT válido) ───────────────────────────

@app.get("/content/quiz1")
def get_quiz1(_user=Depends(get_current_user)):
    """Cuestionario 1: Infraestructura, IAM y modelos de servicio (T1-T7)."""
    return {
        "title": "Cuestionario 1 — Infraestructura, IAM y Modelos de Servicio",
        "questions": QUIZ1_DATA
    }


@app.get("/content/quiz2")
def get_quiz2(_user=Depends(get_current_user)):
    """Cuestionario 2: EC2 avanzado, EBS, AMI y escalabilidad (T8-T13)."""
    return {
        "title": "Cuestionario 2 — EC2 Avanzado, EBS, AMI y Escalabilidad",
        "questions": QUIZ2_DATA
    }


@app.get("/content/simulator")
def get_simulator(_user=Depends(get_current_user)):
    """Simulador de escenarios practicos (12 escenarios)."""
    return {
        "title": "Simulador de Escenarios Practicos",
        "scenarios": SIMULATOR_DATA
    }


@app.get("/content/vsguide")
def get_vsguide(_user=Depends(get_current_user)):
    """Guia comparativa VS de servicios AWS."""
    return {
        "title": "Guia Comparativa de Servicios AWS",
        "comparisons": VSGUIDE_DATA
    }


@app.get("/content/memocards")
def get_memocards(_user=Depends(get_current_user)):
    """Tarjetas mnemotecnicas de reglas clave."""
    return {
        "title": "Reglas Mnemotecnicas",
        "cards": MEMOCARDS_DATA
    }

# ─── Endpoint de PDF — Guia de Estudio Completa ──────────────────────────────

@app.get("/api/study-guide/pdf")
def download_study_guide(_user=Depends(get_current_user)):
    """
    Genera y descarga un PDF completo con toda la guia de estudio AWS CCP.
    Requiere autenticacion JWT valida.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
            PageBreak, HRFlowable
        )
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="Libreria reportlab no instalada. Ejecuta: pip install reportlab"
        )

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=2*cm,
        title="AWS CCP - Guia de Estudio Completa"
    )

    styles = getSampleStyleSheet()

    # Estilos personalizados
    style_title = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=28,
        textColor=colors.HexColor('#FF9900'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    style_subtitle = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#232F3E'),
        spaceAfter=8,
        alignment=TA_CENTER
    )
    style_h1 = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#FF9900'),
        spaceBefore=16,
        spaceAfter=8,
        fontName='Helvetica-Bold',
        borderPad=4
    )
    style_h2 = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor('#232F3E'),
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )
    style_body = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        leading=14,
        alignment=TA_JUSTIFY
    )
    style_rule = ParagraphStyle(
        'Rule',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#7B2D00'),
        backColor=colors.HexColor('#FFF3CD'),
        borderColor=colors.HexColor('#FF9900'),
        borderWidth=1,
        borderPad=8,
        spaceAfter=10,
        spaceBefore=6,
        leading=14
    )
    style_question = ParagraphStyle(
        'Question',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1A1A2E'),
        spaceBefore=8,
        spaceAfter=4,
        fontName='Helvetica-Bold',
        leading=14
    )
    style_answer = ParagraphStyle(
        'Answer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#1B5E20'),
        spaceAfter=4,
        leading=13,
        leftIndent=12
    )
    style_explanation = ParagraphStyle(
        'Explanation',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#424242'),
        spaceAfter=8,
        leading=13,
        leftIndent=12
    )
    style_index = ParagraphStyle(
        'Index',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=5,
        leading=16
    )
    style_trap = ParagraphStyle(
        'Trap',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1A237E'),
        spaceAfter=5,
        leading=14,
        leftIndent=8
    )

    story = []

    # ── PORTADA ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 3*cm))
    story.append(Paragraph("AWS CCP", style_title))
    story.append(Paragraph("Guia de Estudio Completa", style_title))
    story.append(Spacer(1, 1*cm))
    story.append(Paragraph("AWS Certified Cloud Practitioner (CLF-C02)", style_subtitle))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        f"Generado el {datetime.utcnow().strftime('%d/%m/%Y a las %H:%M UTC')}",
        style_subtitle
    ))
    story.append(Spacer(1, 2*cm))

    # Info del examen
    exam_data = [
        ['Preguntas', 'Duracion', 'Puntaje minimo', 'Precio'],
        ['65', '90 minutos', '700 / 1000', '$100 USD'],
    ]
    exam_table = Table(exam_data, colWidths=[4*cm, 4*cm, 4*cm, 4*cm])
    exam_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#232F3E')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#FFF8F0'), colors.white]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(exam_table)
    story.append(Spacer(1, 1*cm))

    # Dominios
    dominios_data = [
        ['Dominio', 'Porcentaje'],
        ['Cloud Concepts', '24%'],
        ['Security & Compliance', '30%'],
        ['Technology', '34%'],
        ['Billing & Pricing', '12%'],
    ]
    dom_table = Table(dominios_data, colWidths=[10*cm, 6*cm])
    dom_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF9900')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#FFF8F0'), colors.white]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(dom_table)
    story.append(PageBreak())

    # ── INDICE ────────────────────────────────────────────────────────────────
    story.append(Paragraph("Indice de Temas", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#FF9900')))
    story.append(Spacer(1, 0.5*cm))

    temas = [
        ("T1", "Servicios Globales vs Regionales"),
        ("T2", "Modelo de Responsabilidad Compartida"),
        ("T3", "Modelos de Servicio Cloud (IaaS / PaaS / SaaS)"),
        ("T4", "Infraestructura Global AWS (Region / AZ / Edge Location)"),
        ("T5", "IAM: Usuarios, Grupos, Politicas y Roles"),
        ("T6", "Metodos de Interaccion con AWS"),
        ("T7", "Opciones de Precios EC2"),
        ("T8", "Escalabilidad y Elasticidad"),
        ("T9", "Tipos de Instancia EC2"),
        ("T10", "Acceso SSH a EC2 y Puertos Clasicos"),
        ("T11", "EBS (Elastic Block Store)"),
        ("T12", "EBS Snapshots"),
        ("T13", "AMI y EC2 Image Builder"),
    ]
    for code, name in temas:
        story.append(Paragraph(f"  {code} — {name}", style_index))

    story.append(PageBreak())

    # ── TEMAS T1-T13 ─────────────────────────────────────────────────────────

    topics_content = [
        {
            "code": "T1",
            "title": "Servicios Globales vs Regionales",
            "concepts": [
                ("Globales", "IAM, Route 53, CloudFront, WAF, Global Accelerator, Shield, Firewall Manager, Organizations, Direct Connect"),
                ("Edge Locations", "CloudFront, Route 53, WAF y Shield operan desde Edge Locations — NO son Regiones ni AZs"),
                ("Regla", "La MAYORIA de servicios AWS son REGIONALES. Los globales son la excepcion"),
            ],
            "rule": "REGLA EXAMEN: Si el servicio es 'IAM, Route 53, CloudFront o Shield' → respuesta: GLOBAL. Para todo lo demas: REGIONAL.",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [1, 2]]
        },
        {
            "code": "T2",
            "title": "Modelo de Responsabilidad Compartida",
            "concepts": [
                ("AWS gestiona", "Hardware, software subyacente, hipervisor, Regiones, AZs, Edge Locations"),
                ("Cliente gestiona", "Datos, IAM, SO invitado (EC2), Security Groups, cifrado cliente/servidor"),
                ("EC2 (IaaS)", "Cliente cuida SO + parches + Security Groups"),
                ("S3/RDS (managed)", "Cliente solo cuida datos e IAM"),
            ],
            "rule": "REGLA EXAMEN: AWS = seguridad 'DEL' cloud (infraestructura). Cliente = seguridad 'EN' el cloud (datos, identidades, configuracion).",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [3, 4]]
        },
        {
            "code": "T3",
            "title": "Modelos de Servicio Cloud (IaaS / PaaS / SaaS)",
            "concepts": [
                ("IaaS (EC2)", "Tu gestionas: SO, parches, runtime, apps, datos. Control maximo."),
                ("PaaS (Elastic Beanstalk)", "Tu gestionas: apps y datos. AWS gestiona SO, runtime e infraestructura."),
                ("SaaS (Rekognition)", "Tu gestionas: solo el uso del servicio. Control minimo."),
            ],
            "rule": "REGLA EXAMEN: 'Solo apps y datos' = PaaS | 'Control total SO' = IaaS | 'Solo usar servicio' = SaaS",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [5]]
        },
        {
            "code": "T4",
            "title": "Infraestructura Global AWS",
            "concepts": [
                ("Region", "Area geografica (ej: us-east-1). Contiene 2+ AZs."),
                ("Zona de Disponibilidad (AZ)", "Uno o mas centros de datos fisicos con energia, redes y conectividad REDUNDANTES e INDEPENDIENTES"),
                ("Edge Location", "Punto de presencia (PoP) para CloudFront/Route53/WAF. NO es Region ni AZ."),
            ],
            "rule": "REGLA EXAMEN: 'Centros de datos discretos con energia redundante' = Zona de Disponibilidad (AZ). Las Regiones contienen AZs. Las Edge Locations solo entregan contenido.",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [6]]
        },
        {
            "code": "T5",
            "title": "IAM: Usuarios, Grupos, Politicas y Roles",
            "concepts": [
                ("Root account", "Solo crear cuenta y activar MFA. NUNCA usar en operaciones diarias."),
                ("Usuario IAM", "Uno por persona. Credenciales permanentes."),
                ("Grupo IAM", "Agrupa usuarios por funcion. Politicas se asignan al GRUPO."),
                ("Politica JSON", "Documento que define permisos (Allow/Deny sobre recursos)."),
                ("Rol IAM", "Para servicios AWS (EC2->S3). NO para personas. Credenciales temporales."),
                ("Principio minimo privilegio", "Dar solo los permisos estrictamente necesarios."),
            ],
            "rule": "REGLA EXAMEN: Politicas van a GRUPOS (no a usuarios directamente). Roles son para SERVICIOS AWS. Root solo para setup inicial con MFA.",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [7]]
        },
        {
            "code": "T6",
            "title": "Metodos de Interaccion con AWS",
            "concepts": [
                ("Consola Web", "Interfaz visual. Ideal para exploracion y configuracion manual."),
                ("AWS CLI", "Linea de comandos. Ideal para automatizacion, scripts, operaciones repetitivas."),
                ("AWS SDK", "APIs en codigo (Python, Java, .NET). Ideal para integrar AWS en aplicaciones."),
            ],
            "rule": "REGLA EXAMEN: 'Automatizar/scripts' = CLI. 'Integrar en aplicacion' = SDK. 'Explorar/configurar visualmente' = Consola.",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [8]]
        },
        {
            "code": "T7",
            "title": "Opciones de Precios EC2",
            "concepts": [
                ("Bajo Demanda", "Sin descuento. Sin compromiso. Patron desconocido o corto plazo."),
                ("Reservada", "Hasta 72% descuento. 1-3 anos. Uso constante predecible."),
                ("Savings Plans", "Hasta 72% descuento. Flexible en tamano/SO/region. Compromiso en $/hora."),
                ("Spot", "Hasta 90% descuento. Puede interrumpirse. Solo cargas tolerantes a interrupciones."),
                ("Host Dedicado", "El mas caro. Servidor fisico completo. Para BYOL y compliance."),
                ("Instancia Dedicada", "Aislamiento de hardware sin control del servidor fisico."),
                ("Reserva de Capacidad", "AZ especifica. Pagas aunque no uses las instancias."),
            ],
            "rule": "REGLA EXAMEN: BYOL/compliance/servidor fisico = Host Dedicado. Tolerante a interrupciones = Spot. Sin compromiso = On-Demand. Carga constante = Reserved.",
            "questions": [q for q in QUIZ1_DATA if q["id"] in [9, 10, 11, 12]]
        },
        {
            "code": "T8",
            "title": "Escalabilidad y Elasticidad",
            "concepts": [
                ("Escalabilidad Vertical", "Mas potencia a la MISMA instancia (scale up)."),
                ("Escalabilidad Horizontal", "MAS instancias en paralelo (scale out). Necesita Load Balancer."),
                ("Elasticidad", "Ajuste AUTOMATICO de recursos segun la demanda en tiempo real."),
                ("Auto Scaling (3 capacidades)", "Minima (siempre corre) / Deseada (carga actual) / Maxima (limite costo)"),
                ("Alta Disponibilidad", "Desplegar en multiples AZs. Si una falla, las otras siguen."),
                ("Escalado dinamico", "Reacciona en tiempo real a metricas de CloudWatch."),
                ("Escalado predictivo", "Anticipa con horario programado."),
            ],
            "rule": "REGLA EXAMEN: Elasticidad = ajuste AUTOMATICO. Alta disponibilidad = MULTIPLES AZs. CloudWatch dispara el escalado.",
            "questions": [q for q in QUIZ2_DATA if q["id"] in [1, 2]]
        },
        {
            "code": "T9",
            "title": "Tipos de Instancia EC2",
            "concepts": [
                ("General Purpose", "Balance CPU/memoria/red. Web servers, repos, DBs pequenas."),
                ("Compute Optimized", "CPU alto rendimiento. Batch, transcoding, servidores de juegos."),
                ("Memory Optimized", "Grandes datasets en RAM. DBs in-memory, analytics, SAP HANA."),
                ("Accelerated Computing", "GPU / co-procesadores. ML, graficos, pattern matching."),
                ("Storage Optimized", "I/O masivo local. DBs NoSQL, data warehouses, streaming."),
                ("HPC Optimized", "CPU HPC a escala. Simulaciones complejas, deep learning."),
            ],
            "rule": "REGLA EXAMEN: El nombre describe el RECURSO que optimiza. 'BD en memoria' = Memory. 'GPU/ML' = Accelerated. 'Millones I/O/seg' = Storage.",
            "questions": []
        },
        {
            "code": "T10",
            "title": "Acceso SSH a EC2 y Puertos Clasicos",
            "concepts": [
                ("Puerto 21", "FTP — File Transfer Protocol"),
                ("Puerto 22", "SSH (Linux) y SFTP (FTP sobre SSH)"),
                ("Puerto 80", "HTTP — web sin cifrar"),
                ("Puerto 443", "HTTPS — web cifrada"),
                ("Puerto 3389", "RDP — Remote Desktop Protocol (Windows)"),
                ("EC2 Instance Connect", "Conexion desde browser. Todos los SO. Sin cliente SSH."),
                ("Timeout SSH", "Problema de Security Group (puerto 22 cerrado)"),
                ("Connection refused", "SSH no esta corriendo en la instancia"),
            ],
            "rule": "REGLA EXAMEN: 22=SSH Linux, 3389=RDP Windows, 443=HTTPS. EC2 Instance Connect = browser, sin SSH instalado.",
            "questions": [q for q in QUIZ2_DATA if q["id"] in [4, 5]]
        },
        {
            "code": "T11",
            "title": "EBS (Elastic Block Store)",
            "concepts": [
                ("Definicion", "Unidad de almacenamiento en bloque adjunta a EC2 por red. 'Memoria USB de red'."),
                ("AZ especifica", "Atada a UNA AZ. No puede moverse directamente entre AZs."),
                ("Persistencia", "Persiste datos aunque se DETENGA la instancia (no solo al terminar)."),
                ("Facturacion", "Por capacidad provisionada (GB+IOPS), no por uso real."),
                ("Root — Delete on Termination", "ACTIVADO por defecto. Se BORRA al terminar la instancia."),
                ("Adicional — Delete on Termination", "DESACTIVADO por defecto. Se CONSERVA al terminar."),
                ("Mover entre AZs", "Snapshot del volumen → restaurar en AZ destino."),
            ],
            "rule": "REGLA EXAMEN: EBS atado a UNA AZ. Root se borra al terminar (por defecto). Adicional se conserva. Para mover: snapshot primero.",
            "questions": [q for q in QUIZ2_DATA if q["id"] in [6, 7]]
        },
        {
            "code": "T12",
            "title": "EBS Snapshots",
            "concepts": [
                ("Definicion", "Backup puntual (point-in-time) de un volumen EBS guardado en S3."),
                ("Sin desconectar", "No es necesario desconectar el volumen (pero se recomienda)."),
                ("Uso principal", "Copiar datos entre AZs y entre Regiones."),
                ("Snapshot Archive", "75% mas barato. Restauracion: 24-72 horas."),
                ("Recycle Bin", "Retiene snapshots eliminados. Periodo: 1 dia a 1 ano."),
            ],
            "rule": "REGLA EXAMEN: Snapshots = backups en S3 copiables entre AZs y Regiones. Archive = barato pero lento (24-72h recuperacion).",
            "questions": [q for q in QUIZ2_DATA if q["id"] in [8]]
        },
        {
            "code": "T13",
            "title": "AMI y EC2 Image Builder",
            "concepts": [
                ("AMI", "Plantilla completa: SO + software + configuracion. Arranque mas rapido."),
                ("AMI vinculada a Region", "Atada a una region. Se puede COPIAR entre regiones."),
                ("AMI Publica", "Proporcionada por AWS: Amazon Linux, Windows, Ubuntu."),
                ("AMI Propia", "La creas y mantienes tu. Para entornos reproducibles."),
                ("AMI Marketplace", "Creada por terceros. Puede tener costo adicional."),
                ("EC2 Image Builder", "Automatiza: crear → probar → distribuir AMIs. Servicio GRATUITO."),
            ],
            "rule": "REGLA EXAMEN: AMI atada a REGION. Para otra region: copiar la AMI. EC2 Image Builder automatiza el pipeline. Es gratuito (solo pagas EC2 y storage usados).",
            "questions": [q for q in QUIZ2_DATA if q["id"] in [9, 10]]
        },
    ]

    for topic in topics_content:
        story.append(Paragraph(f"{topic['code']} — {topic['title']}", style_h1))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#FF9900')))
        story.append(Spacer(1, 0.3*cm))

        # Conceptos clave
        story.append(Paragraph("Conceptos clave:", style_h2))
        concept_data = [["Concepto", "Descripcion"]] + list(topic["concepts"])
        concept_table = Table(concept_data, colWidths=[5*cm, 11*cm])
        concept_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#232F3E')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#FFF8F0'), colors.white]),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#DDDDDD')),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(concept_table)
        story.append(Spacer(1, 0.3*cm))

        # Regla del examen
        story.append(Paragraph(topic["rule"], style_rule))

        # Preguntas de practica
        if topic["questions"]:
            story.append(Paragraph("Preguntas de practica:", style_h2))
            for q in topic["questions"]:
                story.append(Paragraph(f"P: {q['question']}", style_question))
                # Opciones
                for opt in q["options"]:
                    marker = "→ " if opt["id"] in q["correct"] else "   "
                    color_text = colors.HexColor('#1B5E20') if opt["id"] in q["correct"] else colors.HexColor('#424242')
                    story.append(Paragraph(
                        f"{marker}{opt['id']}) {opt['text']}",
                        style_answer if opt["id"] in q["correct"] else style_explanation
                    ))
                story.append(Paragraph(f"Explicacion: {q['explanation']}", style_explanation))
                story.append(Spacer(1, 0.2*cm))

        story.append(PageBreak())

    # ── PALABRAS CLAVE TRAMPA ─────────────────────────────────────────────────
    story.append(Paragraph("Palabras Clave Trampa del Examen", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#FF9900')))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        "Estas frases en el enunciado son pistas para la respuesta correcta:",
        style_body
    ))
    story.append(Spacer(1, 0.3*cm))

    trampas = [
        ("MOST cost-effective", "Busca la opcion mas barata que CUMPLA el requisito (no solo la mas barata)."),
        ("LEAST operational overhead", "Servicio managed o serverless gana casi siempre (menos trabajo manual)."),
        ("scalable AND highly available", "Multiples AZs + Auto Scaling."),
        ("compliance / BYOL / physical server", "Host Dedicado (servidor fisico completo)."),
        ("tolerates interruptions / fault tolerant", "Spot Instances (maximo ahorro para cargas interrumpibles)."),
        ("unknown usage pattern / no commitment", "On-Demand (sin compromiso previo)."),
        ("predictable / constant workload", "Reserved Instances o Savings Plans."),
        ("centros de datos discretos", "Zona de Disponibilidad (AZ), no Region ni Edge."),
        ("sin pasar por Internet publico", "VPC Endpoint (Gateway para S3/DynamoDB, Interface para lo demas)."),
        ("datos sensibles en S3 / PII", "Amazon Macie (descubrimiento de datos sensibles)."),
        ("llamadas API sospechosas / cuenta comprometida", "Amazon GuardDuty (deteccion de amenazas)."),
        ("retension 7-10 anos / datos de auditoria", "S3 Glacier Deep Archive (mas economico, recuperacion 12-48h)."),
        ("failover automatico de base de datos", "RDS Multi-AZ (alta disponibilidad, NO escala lecturas)."),
        ("escalar lecturas de base de datos", "RDS Read Replicas (no Multi-AZ que no recibe lecturas en standby)."),
        ("estimar costos SIN cuenta AWS", "AWS Pricing Calculator (pre-migracion, no requiere cuenta activa)."),
        ("control total del servidor fisico", "Host Dedicado (unico con control de ubicacion y BYOL)."),
        ("solo quiero gestionar apps y datos", "PaaS (Elastic Beanstalk, no IaaS ni SaaS)."),
        ("automatizar con scripts", "AWS CLI (no Consola Web, no SDK)."),
        ("integrar AWS en mi aplicacion de codigo", "AWS SDK (no CLI, no Consola Web)."),
    ]

    for keyword, tip in trampas:
        story.append(Paragraph(
            f'<b>"{keyword}"</b> → {tip}',
            style_trap
        ))
        story.append(Spacer(1, 0.1*cm))

    story.append(Spacer(1, 1*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CCCCCC')))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "AWS CCP Study App — Guia generada automaticamente. Puntaje minimo: 700/1000. Exito en tu examen!",
        style_subtitle
    ))

    # Construir PDF
    doc.build(story)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=AWS_CCP_Guia_Estudio.pdf",
            "Content-Type": "application/pdf"
        }
    )
