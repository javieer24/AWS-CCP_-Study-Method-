# main.py — Servidor principal FastAPI con todos los endpoints (AWS SAA-C03)

import io
import json
import os
import random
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
from models import AccessRequest, User, LoginAttempt, StudyTimeEntry, SimulatorProgress
from auth import hash_password, verify_password, create_access_token, decode_token
from email_service import notify_admin_new_request, notify_user_approved
from content_data import QUESTIONS_DATA, FLASHCARDS_DATA
import floci_labs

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
    title="AWS SAA-C03 Study API",
    description="Backend para la plataforma de estudio AWS Certified Solutions Architect Associate (SAA-C03)",
    version="1.0.0"
)

# ─── CORS ────────────────────────────────────────────────────────────────────

# Puerto 5174 (en vez de 5173) para poder correr esta app junto a la de CCP sin colisionar.
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5174")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174",
        "http://localhost:4174",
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

DOMAINS = {"SEC", "RES", "PERF", "COST"}
DOMAIN_WEIGHTS = {"SEC": 30, "RES": 26, "PERF": 24, "COST": 20}
DOMAIN_NAMES = {
    "SEC": "Security",
    "RES": "Resilience",
    "PERF": "Performance",
    "COST": "Cost Optimization",
}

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

class StudyTimeDeltaSchema(BaseModel):
    module_label: str
    delta_seconds: int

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
    return {"status": "ok", "message": "AWS SAA-C03 Study API funcionando correctamente"}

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

@app.get("/content/questions")
def get_questions(
    domain: Optional[str] = None,
    limit: Optional[int] = None,
    _user=Depends(get_current_user)
):
    """
    Banco completo de preguntas SAA-C03 (232 preguntas).
    Filtrable por dominio (SEC, RES, PERF, COST) y limitable con `limit` para armar simulacros.
    """
    questions = QUESTIONS_DATA
    if domain:
        domain = domain.upper()
        if domain not in DOMAINS:
            raise HTTPException(status_code=400, detail=f"Dominio invalido. Usa uno de: {sorted(DOMAINS)}")
        questions = [q for q in questions if q["domain"] == domain]

    if limit:
        questions = questions[:limit]

    return {
        "title": "Banco de Preguntas — AWS SAA-C03",
        "total": len(questions),
        "questions": questions
    }


@app.get("/content/domain/{domain}")
def get_questions_by_domain(domain: str, _user=Depends(get_current_user)):
    """Preguntas filtradas por uno de los 4 dominios oficiales del examen SAA-C03."""
    domain = domain.upper()
    if domain not in DOMAINS:
        raise HTTPException(status_code=400, detail=f"Dominio invalido. Usa uno de: {sorted(DOMAINS)}")

    questions = [q for q in QUESTIONS_DATA if q["domain"] == domain]
    return {
        "title": f"Dominio {domain} — {DOMAIN_NAMES[domain]} ({DOMAIN_WEIGHTS[domain]}%)",
        "domain": domain,
        "weight_pct": DOMAIN_WEIGHTS[domain],
        "total": len(questions),
        "questions": questions
    }


@app.get("/content/flashcards")
def get_flashcards(domain: Optional[str] = None, _user=Depends(get_current_user)):
    """Tarjetas de repaso rapido (198 flashcards), filtrables por dominio."""
    cards = FLASHCARDS_DATA
    if domain:
        domain = domain.upper()
        if domain not in DOMAINS:
            raise HTTPException(status_code=400, detail=f"Dominio invalido. Usa uno de: {sorted(DOMAINS)}")
        cards = [c for c in cards if c["domain"] == domain]

    return {
        "title": "Flashcards — AWS SAA-C03",
        "total": len(cards),
        "cards": cards
    }


@app.get("/content/simulator")
def get_simulator_exam(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Simulacro de examen: selecciona 65 preguntas (tamano real del examen SAA-C03)
    respetando aproximadamente el peso oficial de cada dominio.

    Rotacion: se prioriza por dominio las preguntas aun no vistas en el ciclo
    actual del usuario (tabla SimulatorProgress.seen_ids). Si un dominio no
    tiene suficientes preguntas no vistas, se completa con ya vistas (mas
    antiguas primero, por orden de QUESTIONS_DATA) para no repetir de mas.
    Cuando TODAS las preguntas del banco (331) ya fueron vistas, se reinicia
    el ciclo (nueva "vuelta"/lap) antes de seleccionar.
    """
    exam_size = 65
    all_ids = [q["id"] for q in QUESTIONS_DATA]

    progress = db.query(SimulatorProgress).filter(
        SimulatorProgress.user_id == current_user.id
    ).first()
    if not progress:
        progress = SimulatorProgress(user_id=current_user.id, seen_ids="[]", lap=1)
        db.add(progress)
        db.commit()
        db.refresh(progress)

    try:
        seen_ids = set(json.loads(progress.seen_ids or "[]"))
    except (ValueError, TypeError):
        seen_ids = set()

    # Si ya se vio todo el banco, se reinicia el ciclo (nueva vuelta).
    if seen_ids.issuperset(all_ids):
        seen_ids = set()
        progress.lap = (progress.lap or 1) + 1

    selected = []
    for domain, weight in DOMAIN_WEIGHTS.items():
        count = round(exam_size * weight / 100)
        domain_questions = [q for q in QUESTIONS_DATA if q["domain"] == domain]
        unseen = [q for q in domain_questions if q["id"] not in seen_ids]
        already_seen = [q for q in domain_questions if q["id"] in seen_ids]

        random.shuffle(unseen)
        picked = unseen[:count]
        if len(picked) < count:
            remaining = count - len(picked)
            random.shuffle(already_seen)
            picked.extend(already_seen[:remaining])
        selected.extend(picked)

    for q in selected:
        seen_ids.add(q["id"])

    progress.seen_ids = json.dumps(sorted(seen_ids))
    db.commit()

    return {
        "title": "Simulacro de Examen — AWS SAA-C03",
        "total": len(selected),
        "duration_minutes": 130,
        "passing_score": 720,
        "max_score": 1000,
        "questions": selected
    }


@app.get("/content/simulator/progress")
def get_simulator_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Progreso de rotacion del simulacro: cuantas de las 331 preguntas ya se vieron en el ciclo actual."""
    total_bank = len(QUESTIONS_DATA)
    progress = db.query(SimulatorProgress).filter(
        SimulatorProgress.user_id == current_user.id
    ).first()

    if not progress:
        return {"seen": 0, "total": total_bank, "lap": 1}

    try:
        seen_ids = json.loads(progress.seen_ids or "[]")
    except (ValueError, TypeError):
        seen_ids = []

    return {"seen": len(seen_ids), "total": total_bank, "lap": progress.lap or 1}

# ─── Endpoint de PDF — Guia de Estudio Completa ──────────────────────────────

@app.get("/api/study-guide/pdf")
def download_study_guide(_user=Depends(get_current_user)):
    """
    Genera y descarga un PDF resumen con la guia de estudio AWS SAA-C03:
    datos del examen, pesos por dominio y una muestra de preguntas por dominio.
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
        from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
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
        title="AWS SAA-C03 - Guia de Estudio"
    )

    styles = getSampleStyleSheet()

    style_title = ParagraphStyle(
        'CustomTitle', parent=styles['Title'], fontSize=28,
        textColor=colors.HexColor('#FF9900'), spaceAfter=20,
        alignment=TA_CENTER, fontName='Helvetica-Bold'
    )
    style_subtitle = ParagraphStyle(
        'CustomSubtitle', parent=styles['Normal'], fontSize=14,
        textColor=colors.HexColor('#232F3E'), spaceAfter=8, alignment=TA_CENTER
    )
    style_h1 = ParagraphStyle(
        'H1', parent=styles['Heading1'], fontSize=16,
        textColor=colors.HexColor('#FF9900'), spaceBefore=16, spaceAfter=8,
        fontName='Helvetica-Bold'
    )
    style_question = ParagraphStyle(
        'Question', parent=styles['Normal'], fontSize=10,
        textColor=colors.HexColor('#1A1A2E'), spaceBefore=8, spaceAfter=4,
        fontName='Helvetica-Bold', leading=14
    )
    style_answer = ParagraphStyle(
        'Answer', parent=styles['Normal'], fontSize=9,
        textColor=colors.HexColor('#1B5E20'), spaceAfter=4, leading=13, leftIndent=12
    )
    style_explanation = ParagraphStyle(
        'Explanation', parent=styles['Normal'], fontSize=9,
        textColor=colors.HexColor('#424242'), spaceAfter=8, leading=13, leftIndent=12
    )

    story = []

    # ── PORTADA ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 3*cm))
    story.append(Paragraph("AWS SAA-C03", style_title))
    story.append(Paragraph("Guia de Estudio", style_title))
    story.append(Spacer(1, 1*cm))
    story.append(Paragraph("AWS Certified Solutions Architect — Associate (SAA-C03)", style_subtitle))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        f"Generado el {datetime.utcnow().strftime('%d/%m/%Y a las %H:%M UTC')}",
        style_subtitle
    ))
    story.append(Spacer(1, 2*cm))

    # Datos del examen (verificados contra el exam guide oficial SAA-C03)
    exam_data = [
        ['Preguntas', 'Duracion', 'Puntaje minimo', 'Precio'],
        ['65', '130 minutos', '720 / 1000', '$150 USD'],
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

    # Dominios (segun el exam guide oficial SAA-C03)
    dominios_data = [['Dominio', 'Porcentaje']] + [
        [f"{DOMAIN_NAMES[d]}", f"{DOMAIN_WEIGHTS[d]}%"] for d in ["SEC", "RES", "PERF", "COST"]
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

    # ── MUESTRA DE PREGUNTAS POR DOMINIO ─────────────────────────────────────
    for domain in ["SEC", "RES", "PERF", "COST"]:
        story.append(Paragraph(f"{DOMAIN_NAMES[domain]} ({DOMAIN_WEIGHTS[domain]}%)", style_h1))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#FF9900')))
        story.append(Spacer(1, 0.3*cm))

        sample = [q for q in QUESTIONS_DATA if q["domain"] == domain][:8]
        for q in sample:
            story.append(Paragraph(f"P: {q['question']}", style_question))
            for opt in q["options"]:
                is_correct = opt["id"] in q["correct"]
                marker = "→ " if is_correct else "   "
                story.append(Paragraph(
                    f"{marker}{opt['id']}) {opt['text']}",
                    style_answer if is_correct else style_explanation
                ))
            story.append(Paragraph(f"Explicacion: {q['explanation']}", style_explanation))
            story.append(Spacer(1, 0.15*cm))

        story.append(PageBreak())

    story.append(Spacer(1, 1*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CCCCCC')))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "AWS SAA-C03 Study App — Guia generada automaticamente. Puntaje minimo: 720/1000. Exito en tu examen!",
        style_subtitle
    ))

    doc.build(story)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=AWS_SAA-C03_Guia_Estudio.pdf",
            "Content-Type": "application/pdf"
        }
    )


# ─── Labs Floci — ejecución en vivo de demos AWS sobre el emulador local ────
# Requiere Docker + Floci corriendo en localhost:4566. Si no está disponible,
# cada endpoint responde 503 con un mensaje claro (nunca 500 ni crash).

@app.get("/labs/floci/health")
def labs_floci_health(_user: User = Depends(get_current_user)):
    """Comprueba si Floci está corriendo. No requiere que esté activo."""
    return floci_labs.check_floci_health()


def _run_lab(fn):
    try:
        return fn()
    except floci_labs.FlociUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Error ejecutando el lab: {exc}")


@app.post("/labs/floci/s3")
def labs_floci_s3(_user: User = Depends(get_current_user)):
    """Demo en vivo: bucket S3, objeto, URL prefirmada y lifecycle rule."""
    return _run_lab(floci_labs.run_s3_demo)


@app.post("/labs/floci/sqs-fifo")
def labs_floci_sqs_fifo(_user: User = Depends(get_current_user)):
    """Demo en vivo: cola SQS FIFO con MessageGroupId y orden garantizado."""
    return _run_lab(floci_labs.run_sqs_fifo_demo)


@app.post("/labs/floci/kinesis")
def labs_floci_kinesis(_user: User = Depends(get_current_user)):
    """Demo en vivo: stream de Kinesis con partition keys por shard."""
    return _run_lab(floci_labs.run_kinesis_demo)


@app.post("/labs/floci/dynamodb")
def labs_floci_dynamodb(_user: User = Depends(get_current_user)):
    """Demo en vivo: tabla DynamoDB con clave compuesta y query por partición."""
    return _run_lab(floci_labs.run_dynamodb_demo)


@app.post("/labs/floci/lambda")
def labs_floci_lambda(_user: User = Depends(get_current_user)):
    """Demo en vivo: función Lambda inline, invocación síncrona y respuesta real."""
    return _run_lab(floci_labs.run_lambda_demo)


@app.post("/labs/floci/sns")
def labs_floci_sns(_user: User = Depends(get_current_user)):
    """Demo en vivo: fan-out de SNS a una cola SQS suscrita."""
    return _run_lab(floci_labs.run_sns_demo)


@app.post("/labs/floci/iam-sts")
def labs_floci_iam_sts(_user: User = Depends(get_current_user)):
    """Demo en vivo: rol IAM, política adjunta y credenciales temporales via STS."""
    return _run_lab(floci_labs.run_iam_sts_demo)


@app.post("/labs/floci/cloudformation")
def labs_floci_cloudformation(_user: User = Depends(get_current_user)):
    """Demo en vivo: stack de CloudFormation con un bucket S3, deploy y cleanup."""
    return _run_lab(floci_labs.run_cloudformation_demo)


@app.post("/labs/floci/step-functions")
def labs_floci_step_functions(_user: User = Depends(get_current_user)):
    """Demo en vivo: state machine de 3 estados (Validate→Process→Notify), ejecución real y su historial de transiciones."""
    return _run_lab(floci_labs.run_step_functions_demo)


@app.post("/labs/floci/eventbridge")
def labs_floci_eventbridge(_user: User = Depends(get_current_user)):
    """Demo en vivo: event bus + regla con patrón + target SQS; solo el evento que matchea el patrón llega a la cola."""
    return _run_lab(floci_labs.run_eventbridge_demo)


@app.post("/labs/floci/secrets-manager")
def labs_floci_secrets_manager(_user: User = Depends(get_current_user)):
    """Demo en vivo: crear un secreto, leerlo, rotarlo (nueva versión) y mostrar el cambio real de versión."""
    return _run_lab(floci_labs.run_secrets_manager_demo)


@app.post("/labs/floci/ec2")
def labs_floci_ec2(_user: User = Depends(get_current_user)):
    """Demo en vivo: instancia EC2 (contenedor Docker real en Floci) con un rol IAM vía instance profile, running y terminate."""
    return _run_lab(floci_labs.run_ec2_demo)


@app.post("/labs/floci/api-gateway")
def labs_floci_api_gateway(_user: User = Depends(get_current_user)):
    """Demo en vivo: REST API con integración MOCK, deploy a un stage e invocación real contra el endpoint execute-api."""
    return _run_lab(floci_labs.run_api_gateway_demo)


@app.post("/labs/floci/kms")
def labs_floci_kms(_user: User = Depends(get_current_user)):
    """Demo en vivo: clave KMS simétrica real, cifrado/descifrado (envelope encryption), alias y rotación."""
    return _run_lab(floci_labs.run_kms_demo)


@app.post("/labs/floci/cloudwatch")
def labs_floci_cloudwatch(_user: User = Depends(get_current_user)):
    """Demo en vivo: métrica custom + alarma con transición real de estado observada via describe_alarms."""
    return _run_lab(floci_labs.run_cloudwatch_demo)


@app.post("/labs/floci/route53")
def labs_floci_route53(_user: User = Depends(get_current_user)):
    """Demo en vivo: hosted zone privada, registro A, lectura real del registro y cleanup."""
    return _run_lab(floci_labs.run_route53_demo)


# ─── Tiempo de estudio — persistencia en backend (cross-origin, multi-app) ──
# Reemplaza/complementa el tracking puramente localStorage: el frontend (SAA-C03
# y el portal en localhost:3000, otro origen) puede leer el total autoritativo
# via GET, y el hook de tracking envia deltas periodicos via POST.

@app.post("/study-time")
def post_study_time(
    data: StudyTimeDeltaSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Incrementa (no reemplaza) el acumulado de segundos de un usuario para un
    modulo. Upsert: crea la fila si no existe, o suma al valor existente.
    """
    if data.delta_seconds <= 0 or not data.module_label:
        return {"message": "Sin cambios", "module_label": data.module_label, "seconds": 0}

    entry = db.query(StudyTimeEntry).filter(
        StudyTimeEntry.user_id == current_user.id,
        StudyTimeEntry.module_label == data.module_label
    ).first()

    if entry:
        entry.seconds = (entry.seconds or 0) + data.delta_seconds
    else:
        entry = StudyTimeEntry(
            user_id=current_user.id,
            module_label=data.module_label,
            seconds=data.delta_seconds
        )
        db.add(entry)

    db.commit()
    db.refresh(entry)

    return {"message": "Tiempo registrado", "module_label": entry.module_label, "seconds": entry.seconds}


@app.get("/study-time")
def get_study_time(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna el desglose de tiempo de estudio por modulo del usuario autenticado."""
    entries = db.query(StudyTimeEntry).filter(
        StudyTimeEntry.user_id == current_user.id
    ).order_by(StudyTimeEntry.seconds.desc()).all()

    modules = [{"label": e.module_label, "seconds": e.seconds or 0} for e in entries]
    total_seconds = sum(m["seconds"] for m in modules)

    return {"modules": modules, "total_seconds": total_seconds}
