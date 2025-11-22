import datetime
from typing import Optional, List, Dict
from src import config


DURACION_TURNO_MINUTOS = config.DURACION_TURNO_MINUTOS


def medico_disponible(horarios: List[Dict], fecha_iso: str, hora_iso: str) -> bool:
    try:
        fecha = datetime.date.fromisoformat(fecha_iso)
        hora = datetime.time.fromisoformat(hora_iso)
    except Exception:
        return False

    hora_datetime = datetime.datetime.combine(fecha, hora)
    hora_fin_datetime = hora_datetime + datetime.timedelta(minutes=DURACION_TURNO_MINUTOS)
    hora_fin = hora_fin_datetime.time()

    weekday_map = {0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves", 4: "Viernes", 5: "Sábado", 6: "Domingo"}
    dia_nombre = weekday_map[fecha.weekday()]

    for h in horarios:
        if h.get("dia_semana") != dia_nombre:
            continue
        try:
            desde = datetime.time.fromisoformat(h.get("hora_desde"))
            hasta = datetime.time.fromisoformat(h.get("hora_hasta"))
        except Exception:
            continue
        if desde <= hora and hora_fin <= hasta:
            return True
    return False


def turnos_se_solapan(hora1_iso: str, hora2_iso: str, duracion_minutos: int = DURACION_TURNO_MINUTOS) -> bool:
    try:
        hora1 = datetime.time.fromisoformat(hora1_iso)
        hora2 = datetime.time.fromisoformat(hora2_iso)
    except Exception:
        return False
    
    fecha_base = datetime.date.today()
    turno1_inicio = datetime.datetime.combine(fecha_base, hora1)
    turno1_fin = turno1_inicio + datetime.timedelta(minutes=duracion_minutos)
    
    turno2_inicio = datetime.datetime.combine(fecha_base, hora2)
    turno2_fin = turno2_inicio + datetime.timedelta(minutes=duracion_minutos)

    return turno1_inicio < turno2_fin and turno2_inicio < turno1_fin


def horarios_se_solapan(horario1_desde: str, horario1_hasta: str, horario2_desde: str, horario2_hasta: str) -> bool:
    try:
        h1_desde = datetime.time.fromisoformat(horario1_desde)
        h1_hasta = datetime.time.fromisoformat(horario1_hasta)
        h2_desde = datetime.time.fromisoformat(horario2_desde)
        h2_hasta = datetime.time.fromisoformat(horario2_hasta)
    except Exception:
        return False
    
    fecha_base = datetime.date.today()
    h1_inicio = datetime.datetime.combine(fecha_base, h1_desde)
    h1_fin = datetime.datetime.combine(fecha_base, h1_hasta)
    h2_inicio = datetime.datetime.combine(fecha_base, h2_desde)
    h2_fin = datetime.datetime.combine(fecha_base, h2_hasta)

    return h1_inicio < h2_fin and h2_inicio < h1_fin


def validar_solapamiento_horarios_medico(medico_id: int, nuevo_horario: Dict, horarios_existentes: List[Dict], excluir_horario_id: Optional[int] = None) -> Optional[str]:
    dia_nuevo = nuevo_horario.get('dia_semana')
    desde_nuevo = nuevo_horario.get('hora_desde')
    hasta_nuevo = nuevo_horario.get('hora_hasta')
    
    if not dia_nuevo or not desde_nuevo or not hasta_nuevo:
        return "Horario incompleto: faltan dia_semana, hora_desde o hora_hasta"
    
    try:
        datetime.time.fromisoformat(desde_nuevo)
        datetime.time.fromisoformat(hasta_nuevo)
    except Exception:
        return "Formato de hora inválido. Use HH:MM"
    
    if desde_nuevo >= hasta_nuevo:
        return "La hora de inicio debe ser anterior a la hora de fin"
    
    for horario in horarios_existentes:
        if horario.get('dia_semana') != dia_nuevo:
            continue
        if excluir_horario_id and horario.get('id_horario') == excluir_horario_id:
            continue
        
        desde_existente = horario.get('hora_desde')
        hasta_existente = horario.get('hora_hasta')
        
        if horarios_se_solapan(desde_nuevo, hasta_nuevo, desde_existente, hasta_existente):
            return f"El horario se solapa con un horario existente ({desde_existente} - {hasta_existente}) en {dia_nuevo}"
    
    return None
