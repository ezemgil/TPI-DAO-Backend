import re
import datetime


def validate_identifier(name: str) -> None:
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
        raise ValueError(f"Identificador inválido: {name!r}")


def is_valid_dni(nro: str) -> bool:
    if not isinstance(nro, str):
        return False
    nro = nro.strip()
    if not nro.isdigit():
        return False
    if not (7 <= len(nro) <= 9):
        return False
    try:
        val = int(nro)
    except ValueError:
        return False
    if val < 1_000_000 or val > 50_000_000:
        return False
    if val < 0 or val > 100_000_000:
        return False
    return True


def can_schedule_after_hours(fecha_iso: str, hora_iso: str, hours: int = 24) -> bool:
    try:
        fecha = datetime.date.fromisoformat(fecha_iso)
        hora = datetime.time.fromisoformat(hora_iso)
    except Exception:
        return False
    dt = datetime.datetime.combine(fecha, hora)
    now = datetime.datetime.now()
    delta = dt - now
    return delta >= datetime.timedelta(hours=hours)


def is_at_least_hours_before(fecha_iso: str, hora_iso: str, hours: int = 24) -> bool:
    return can_schedule_after_hours(fecha_iso, hora_iso, hours)
