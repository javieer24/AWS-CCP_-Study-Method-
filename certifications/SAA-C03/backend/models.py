# models.py — Modelos de base de datos con SQLAlchemy

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, func
from database import Base


class AccessRequest(Base):
    """
    Solicitudes de acceso de usuarios nuevos.
    Estado: PENDIENTE → APROBADO o RECHAZADO
    """
    __tablename__ = "access_requests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)                          # Nombre del solicitante
    email = Column(String, unique=True, nullable=False, index=True)  # Correo único
    status = Column(String, default="PENDIENTE")                   # PENDIENTE / APROBADO / RECHAZADO
    created_at = Column(DateTime, default=func.now())             # Fecha de solicitud
    approved_at = Column(DateTime, nullable=True)                  # Fecha de aprobación


class User(Base):
    """
    Usuarios aprobados con acceso al contenido de estudio.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)               # Contraseña hasheada con bcrypt
    is_active = Column(Boolean, default=True)                      # False = acceso revocado
    created_at = Column(DateTime, default=func.now())
    last_login = Column(DateTime, nullable=True)                   # Último acceso registrado
    failed_attempts = Column(Integer, default=0)                   # Intentos fallidos consecutivos
    blocked_until = Column(DateTime, nullable=True)                # Bloqueado hasta esta fecha


class LoginAttempt(Base):
    """
    Registro de intentos de login fallidos por IP para rate limiting.
    """
    __tablename__ = "login_attempts"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String, nullable=False, index=True)
    attempts = Column(Integer, default=0)                          # Conteo de intentos fallidos
    blocked_until = Column(DateTime, nullable=True)               # Hasta cuándo está bloqueado
    last_attempt = Column(DateTime, default=func.now())


class StudyTimeEntry(Base):
    """
    Tiempo de estudio acumulado por usuario y modulo/seccion.
    Una fila por (user_id, module_label); `seconds` es un acumulador total
    que se incrementa (upsert), no un registro por evento.
    Tabla nueva: se crea via Base.metadata.create_all, sin migracion ALTER.
    """
    __tablename__ = "study_time_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    module_label = Column(String, nullable=False, index=True)
    seconds = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class SimulatorProgress(Base):
    """
    Progreso de rotacion del simulacro de examen por usuario.
    `seen_ids` es un JSON (lista de strings) con los ids de pregunta ya
    vistos en el ciclo de rotacion actual. Cuando el pool de no-vistas se
    agota, se reinicia el ciclo (se vacia `seen_ids`) y se incrementa `lap`.
    Una fila por usuario. Tabla nueva: se crea via Base.metadata.create_all,
    sin migracion ALTER.
    """
    __tablename__ = "simulator_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    seen_ids = Column(String, nullable=False, default="[]")  # JSON list de question ids (str)
    lap = Column(Integer, default=1, nullable=False)          # numero de vuelta/ciclo completo
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
