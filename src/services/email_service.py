from __future__ import annotations

import logging
import os
from string import Template
from typing import Optional

from flask import current_app

try:
    from flask_mail import Mail, Message 
except Exception:
    Mail = None
    Message = None

from src import config
from src.errors.validation_error import ValidationError


logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self, mail: Optional["Mail"] = None):
        if Mail is None:
            raise RuntimeError("flask-mail no está instalado. Instala 'Flask-Mail'.")
        self._mail = mail

    @classmethod
    def init_app(cls, app) -> "EmailService":
        if Mail is None:
            raise RuntimeError("flask-mail no está instalado. Instala 'Flask-Mail'.")
        app.config.setdefault("MAIL_SERVER", config.SMTP_HOST or "")
        if config.SMTP_PORT:
            app.config.setdefault("MAIL_PORT", config.SMTP_PORT)
        app.config.setdefault("MAIL_USERNAME", config.SMTP_USER or "")
        app.config.setdefault("MAIL_PASSWORD", config.SMTP_PASSWORD or "")
        app.config.setdefault("MAIL_DEFAULT_SENDER", config.SMTP_USER or "noreply@example.com")
        mail = Mail(app)
        svc = cls(mail)
        app.extensions = getattr(app, "extensions", {})
        app.extensions["email_service"] = svc
        return svc

    def _send(self, subject: str, recipients: list[str], body: str, html: Optional[str] = None, attachments: Optional[list] = None) -> None:
        if not recipients:
            raise ValidationError("No hay destinatarios para el correo")
        try:
            msg = Message(subject=subject, recipients=recipients)
            msg.body = body
            if html:
                msg.html = html
            if attachments:
                for att in attachments:
                    try:
                        filename, content_type, data = att
                        msg.attach(filename, content_type, data)
                    except Exception:
                        logger.exception("Error al adjuntar archivo")
            self._mail.send(msg)
            logger.info("Email enviado a %s: %s", recipients, subject)
        except Exception as e:
            logger.exception("Error enviando email: %s", e)
            raise

    def send_recordatorio_turno(self, turno: dict, action_links: dict | None = None, medico_img_url: str | None = None) -> None:
        paciente = turno.get("paciente") or {}
        to = paciente.get("email")
        if not to:
            raise ValidationError("Paciente no tiene email")
        subject = f"Recordatorio: turno {turno.get('fecha')} {turno.get('hora')}"
        body = (
            f"Hola {paciente.get('nombre','')},\n\n"
            f"Te recordamos tu turno el día {turno.get('fecha')} a las {turno.get('hora')}.\n"
            f"Por favor confirma, cancela o reprograma usando el enlace que prefieras.\n\n"
            "Saludos,\nClínica"
        )

        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'emails', 'recordatorio_turno.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        
        logo = getattr(config, 'SERVER_LOGO_URL', None)
        clinic_logo_html = f'<img src="{logo}" alt="Logo" style="height:48px; object-fit:contain;">' if logo else ''
        medico_img_html = f'<img src="{medico_img_url}" alt="Médico" style="height:56px; width:56px; object-fit:cover; border-radius:6px; margin-right:12px;">' if medico_img_url else ''
        
        action_links = action_links or {}
        confirm_url = action_links.get('confirm', '#')
        cancel_url = action_links.get('cancel', '#')
        reprogram_url = action_links.get('reprogram', config.SERVER_URL)
        
        template_vars = {
            'clinic_logo_html': clinic_logo_html,
            'medico_img_html': medico_img_html,
            'patient_name': paciente.get('nombre',''),
            'fecha': turno.get('fecha'),
            'hora': turno.get('hora'),
            'confirm_url': confirm_url,
            'cancel_url': cancel_url,
            'reprogram_url': reprogram_url
        }
        
        html = template.safe_substitute(template_vars)

        self._send(subject, [to], body, html=html)

    def send_reprogramacion(self, turno: dict) -> None:
        paciente = turno.get("paciente") or {}
        to = paciente.get("email")
        if not to:
            raise ValidationError("Paciente no tiene email")
        subject = f"Turno reprogramado: {turno.get('fecha')} {turno.get('hora')}"
        body = (
            f"Hola {paciente.get('nombre','')},\n\n"
            f"Tu turno fue reprogramado al día {turno.get('fecha')} a las {turno.get('hora')}.\n"
            f"Si esto no es correcto, contactanos.\n\n" 
            "Saludos,\nClínica"
        )

        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'emails', 'reprogramacion_turno.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        
        logo = getattr(config, 'SERVER_LOGO_URL', None)
        clinic_logo_html = f'<img src="{logo}" alt="Logo" style="height:48px; object-fit:contain;">' if logo else ''
        medico_img_html = ''
        
        template_vars = {
            'clinic_logo_html': clinic_logo_html,
            'medico_img_html': medico_img_html,
            'patient_name': paciente.get('nombre',''),
            'fecha': turno.get('fecha'),
            'hora': turno.get('hora'),
            'reprogram_url': config.SERVER_URL
        }
        
        html = template.safe_substitute(template_vars)

        self._send(subject, [to], body, html=html)

    def send_confirmacion(self, turno: dict) -> None:
        paciente = turno.get("paciente") or {}
        to = paciente.get("email")
        if not to:
            raise ValidationError("Paciente no tiene email")
        subject = f"Confirmación de turno: {turno.get('fecha')} {turno.get('hora')}"
        body = (
            f"Hola {paciente.get('nombre','')},\n\n"
            f"Tu turno ha sido confirmado para el día {turno.get('fecha')} a las {turno.get('hora')}.\n\n"
            "Saludos,\nClínica"
        )

        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'emails', 'confirmacion_turno.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        
        logo = getattr(config, 'SERVER_LOGO_URL', None)
        clinic_logo_html = f'<img src="{logo}" alt="Logo" style="height:48px; object-fit:contain;">' if logo else ''
        medico_img_html = ''
        
        template_vars = {
            'clinic_logo_html': clinic_logo_html,
            'medico_img_html': medico_img_html,
            'patient_name': paciente.get('nombre',''),
            'fecha': turno.get('fecha'),
            'hora': turno.get('hora'),
            'reprogram_url': config.SERVER_URL
        }
        
        html = template.safe_substitute(template_vars)

        self._send(subject, [to], body, html=html)

    def send_cancelacion(self, turno: dict) -> None:
        paciente = turno.get("paciente") or {}
        to = paciente.get("email")
        if not to:
            raise ValidationError("Paciente no tiene email")
        subject = f"Cancelación de turno: {turno.get('fecha')} {turno.get('hora')}"
        body = (
            f"Hola {paciente.get('nombre','')},\n\n"
            f"Lamentamos informarte que tu turno programado para el día {turno.get('fecha')} a las {turno.get('hora')} ha sido cancelado por falta de confirmación o reprogramación.\n\n"
            "Si deseas, puedes solicitar un nuevo turno desde el sistema.\n\n"
            "Saludos,\nClínica"
        )

        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'emails', 'cancelacion_turno.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        
        logo = getattr(config, 'SERVER_LOGO_URL', None)
        clinic_logo_html = f'<img src="{logo}" alt="Logo" style="height:48px; object-fit:contain;">' if logo else ''
        medico_img_html = ''
        
        template_vars = {
            'clinic_logo_html': clinic_logo_html,
            'medico_img_html': medico_img_html,
            'patient_name': paciente.get('nombre',''),
            'fecha': turno.get('fecha'),
            'hora': turno.get('hora'),
            'reprogram_url': config.SERVER_URL
        }
        
        html = template.safe_substitute(template_vars)

        self._send(subject, [to], body, html=html)


__all__ = ["EmailService"]
