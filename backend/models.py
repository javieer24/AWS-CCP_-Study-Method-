# models.py — Modelos de base de datos con SQLAlchemy

from sqlalchemy import Column, Integer, String, DateTime, Boolean, func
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
