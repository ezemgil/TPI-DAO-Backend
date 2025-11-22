from __future__ import annotations
import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


def _env(name: str, default: Optional[str] = None) -> Optional[str]:
    val = os.getenv(name)
    return val if val is not None else default


HOST: str = _env("APP_HOST", "0.0.0.0")
PORT: int = int(_env("APP_PORT", "5000"))
DEBUG: bool = _env("APP_DEBUG", "False").lower() in ("1", "true", "yes")

SECRET_KEY: str = _env("SECRET_KEY", "changeme")

DATABASE_PATH: str = _env("DATABASE_PATH", "") or "./src/db/clinica-medica.db"

SERVER_URL: str = _env("SERVER_URL", "http://localhost:5000")
SERVER_LOGO_URL: Optional[str] = _env("SERVER_LOGO_URL")

SMTP_HOST: Optional[str] = _env("SMTP_HOST")
SMTP_PORT: Optional[int] = int(_env("SMTP_PORT")) if _env("SMTP_PORT") else None
SMTP_USER: Optional[str] = _env("SMTP_USER")
SMTP_PASSWORD: Optional[str] = _env("SMTP_PASSWORD")

# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME: Optional[str] = _env("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY: Optional[str] = _env("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET: Optional[str] = _env("CLOUDINARY_API_SECRET")

# CORS Configuration
CORS_ORIGINS: list[str] = _env("CORS_ORIGINS", "http://localhost:8080,http://localhost:5173,http://127.0.0.1:8080,http://127.0.0.1:5173").split(',')

# Business Rules
DURACION_TURNO_MINUTOS: int = 30  # Duración estándar de un turno médico en minutos
ANTICIPACION_TURNO_HORAS: int = 0  # Horas de anticipación requeridas para solicitar/confirmar/reprogramar turnos

# API Configuration
API_PREFIX: str = _env("API_PREFIX", "/api/v1")


__all__ = [
    "HOST",
    "PORT",
    "DEBUG",
    "DATABASE_PATH",
    "SERVER_URL",
    "SERVER_LOGO_URL",
    "SECRET_KEY",
    "SMTP_HOST",
    "SMTP_PORT",
    "SMTP_USER",
    "SMTP_PASSWORD",
    "CLOUDINARY_CLOUD_NAME",
    "CLOUDINARY_API_KEY",
    "CLOUDINARY_API_SECRET",
    "CORS_ORIGINS",
    "DURACION_TURNO_MINUTOS",
    "ANTICIPACION_TURNO_HORAS",
    "API_PREFIX",
]
