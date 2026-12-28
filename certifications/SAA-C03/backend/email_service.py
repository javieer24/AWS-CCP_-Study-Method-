# email_service.py — Servicio de envío de correos con Gmail SMTP

import os
import logging
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

GMAIL_USER = os.getenv("GMAIL_USER", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5174")
ADMIN_EMAIL = "javiermonjesnuevo@gmail.com"


async def send_email(to: str, subject: str, body: str) -> bool:
    """
    Envía un correo electrónico usando Gmail SMTP.
    Retorna True si fue exitoso, False si hubo un error.
    """
    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        logger.warning("Variables de correo no configuradas. Correo no enviado.")
        logger.info("Para: %s | Asunto: %s", to, subject)
        return False

    try:
        # Construir el mensaje
        mensaje = MIMEMultipart("alternative")
        mensaje["Subject"] = subject
        mensaje["From"] = GMAIL_USER
        mensaje["To"] = to
        mensaje.attach(MIMEText(body, "plain", "utf-8"))

        # Enviar usando SMTP con TLS (puerto 587)
        await aiosmtplib.send(
            mensaje,
            hostname="smtp.gmail.com",
            port=587,
            start_tls=True,
            username=GMAIL_USER,
            password=GMAIL_APP_PASSWORD,
        )
        logger.info("Correo enviado a %s: %s", to, subject)
        return True
    except Exception as e:
        logger.error("Error enviando correo a %s: %s", to, e)
        return False


async def notify_admin_new_request(user_name: str, user_email: str, request_date: str):
    """
    Notifica al administrador que llegó una nueva solicitud de acceso.
    """
    subject = "Nueva solicitud de acceso - AWS SAA-C03 Study"
    body = f"""Nueva solicitud de acceso recibida.

Nombre: {user_name}
Correo: {user_email}
Fecha: {request_date}

Entra al panel de administrador para aprobar o rechazar la solicitud:
{FRONTEND_URL}/admin

---
Sistema AWS SAA-C03 Study
"""
    await send_email(ADMIN_EMAIL, subject, body)


async def notify_user_approved(user_name: str, user_email: str, password: str):
    """
    Notifica al usuario que su acceso fue aprobado, incluyendo su contraseña.
    """
    subject = "Tu acceso ha sido aprobado - AWS SAA-C03 Study"
    body = f"""Hola {user_name},

Tu acceso a la plataforma de estudio AWS Solutions Architect Associate (SAA-C03) ha sido aprobado.

Entra aqui: {FRONTEND_URL}
Tu correo: {user_email}
Tu contrasena: {password}

Este correo es confidencial. No lo compartas con nadie.

Mucho exito en tu preparacion para la certificacion!

---
Sistema AWS SAA-C03 Study
"""
    await send_email(user_email, subject, body)
