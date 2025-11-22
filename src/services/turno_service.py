from typing import Any, Dict, List, Optional
import datetime
import sqlite3

from ..repositories.turno_repository import TurnoRepository
from ..repositories.paciente_repository import PacienteRepository
from ..repositories.medico_repository import MedicoRepository
from ..repositories.estado_turno_repository import EstadoTurnoRepository
from ..repositories.horario_repository import HorarioRepository
from ..repositories.horarios_medicos_repository import HorariosMedicosRepository
from .base_service import BaseService
from ..db.connection import get_connection
from src.errors import ValidationError, ConflictError
from src.utils.horario_utils import medico_disponible, turnos_se_solapan
from src.utils.validators import can_schedule_after_hours, is_at_least_hours_before
from src.models.states import get_state
from src.config import ANTICIPACION_TURNO_HORAS


class TurnoService(BaseService):
    def __init__(self):
        self.repo = TurnoRepository()
        self._paciente_repo = PacienteRepository()
        self._medico_repo = MedicoRepository()
        self._estado_repo = EstadoTurnoRepository()
        self._horario_repo = HorarioRepository()
        self._horarios_medicos = HorariosMedicosRepository()

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        return self.repo.get_by_id(id_value)

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        return self.repo.get_all(page, per_page, filters=filters)

    def count(self, filters: Dict[str, Any] = None) -> int:
        return self.repo.count(filters=filters)

    def create(self, data: Dict[str, Any]) -> Any:
        if not isinstance(data, dict):
            raise ValidationError("el payload debe ser un objeto JSON")

        required = ["id_paciente", "id_medico", "id_especialidad", "fecha", "hora"]
        for r in required:
            if r not in data:
                raise ValidationError(f"{r} es obligatorio")

        try:
            fecha = datetime.date.fromisoformat(data["fecha"])  # YYYY-MM-DD
        except Exception:
            raise ValidationError("fecha debe tener formato YYYY-MM-DD")
        try:
            hora = datetime.time.fromisoformat(data["hora"])  # HH:MM[:SS]
        except Exception:
            raise ValidationError("hora debe tener formato HH:MM o HH:MM:SS")

        id_paciente = int(data["id_paciente"])
        id_medico = int(data["id_medico"])
        pendiente = self._estado_repo.get_by_name("Pendiente")
        if pendiente is None:
            raise ValidationError("Estado 'Pendiente' no definido en la base de datos")
        id_estado = pendiente.get("id_estado_turno")
        if "id_estado_turno" in data and int(data["id_estado_turno"]) != id_estado:
            raise ValidationError("No puede crear un turno en un estado distinto a 'Pendiente'")

        conn = get_connection()
        try:
            conn.execute("BEGIN")

            if self._paciente_repo.get_by_id(id_paciente) is None:
                raise ValidationError(f"Paciente {id_paciente} no encontrado")
            if self._medico_repo.get_by_id(id_medico) is None:
                raise ValidationError(f"Médico {id_medico} no encontrado")
            if self._estado_repo.get_by_id(id_estado) is None:
                raise ValidationError(f"Estado de turno {id_estado} no encontrado")

            if ANTICIPACION_TURNO_HORAS > 0 and not can_schedule_after_hours(data["fecha"], data["hora"], hours=ANTICIPACION_TURNO_HORAS):
                raise ValidationError(f"Los turnos solo pueden solicitarse con al menos {ANTICIPACION_TURNO_HORAS} horas de anticipación")

            horarios = self._horarios_medicos.list_horarios_for_medico(id_medico)
            if not medico_disponible(horarios, data["fecha"], data["hora"]):
                raise ValidationError("El médico no está disponible en la fecha/hora solicitada")

            turnos_existentes = self.repo.find_active_turnos_by_medico_and_fecha(id_medico, data["fecha"])
            
            for turno_existente in turnos_existentes:
                hora_existente = turno_existente["hora"]
                if turnos_se_solapan(data["hora"], hora_existente):
                    raise ConflictError(
                        f"Conflicto: el médico ya tiene un turno que se solapa con el horario solicitado. "
                        f"Los turnos tienen una duración de 30 minutos."
                    )

            cols = []
            placeholders = []
            values = []
            
            valid_fields = {"id_paciente", "id_medico", "id_especialidad", "fecha", "hora", "observaciones", "id_estado_turno"}
            data_to_insert = {k: v for k, v in data.items() if k in valid_fields}
            data_to_insert["id_estado_turno"] = id_estado
            
            for k, v in data_to_insert.items():
                cols.append(k)
                placeholders.append("?")
                values.append(v)
            cols_sql = ", ".join(cols)
            placeholders_sql = ", ".join(placeholders)
            sql = f"INSERT INTO turnos ({cols_sql}) VALUES ({placeholders_sql})"
            cur = conn.execute(sql, tuple(values))
            conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError as e:
            conn.rollback()
            raise ConflictError("Error de integridad en la base de datos: posible turno duplicado")
        except (ValidationError, ConflictError):
            conn.rollback()
            raise
        except Exception:
            conn.rollback()
            raise

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        # Prevent updates on canceled or absent appointments
        t = self.get_by_id(id_value)
        if not t:
            raise ValidationError(f"Turno {id_value} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        if current in ("Cancelado", "Ausente"):
            raise ValidationError("Un turno no se puede actualizar si ya está cancelado o ausente")
        return self.repo.update(id_value, data)

    def delete(self, id_value: Any) -> int:
        return self.repo.delete(id_value)

    def confirm_turno(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Confirmado"):
            raise ValidationError(f"No se puede confirmar un turno desde el estado {current}")
        if ANTICIPACION_TURNO_HORAS > 0 and not is_at_least_hours_before(t.get("fecha"), t.get("hora"), hours=ANTICIPACION_TURNO_HORAS):
            raise ValidationError(f"La confirmación solo puede realizarse con al menos {ANTICIPACION_TURNO_HORAS} horas de anticipación")
        confirmado = self._estado_repo.get_by_name("Confirmado")
        return self.update(id_turno, {"id_estado_turno": confirmado.get("id_estado_turno")})

    def cancel_turno(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Cancelado"):
            raise ValidationError(f"No se puede cancelar un turno desde el estado {current}")
        cancelado = self._estado_repo.get_by_name("Cancelado")
        return self.update(id_turno, {"id_estado_turno": cancelado.get("id_estado_turno")})

    def mark_completado(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Completado"):
            raise ValidationError(f"No se puede marcar como Completado desde el estado {current}")
        comp = self._estado_repo.get_by_name("Completado")
        return self.update(id_turno, {"id_estado_turno": comp.get("id_estado_turno")})

    def mark_ausente(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Ausente"):
            raise ValidationError(f"No se puede marcar Ausente desde el estado {current}")
        try:
            import datetime as _dt
            turno_dt = _dt.datetime.combine(_dt.date.fromisoformat(t.get("fecha")), _dt.time.fromisoformat(t.get("hora")))
        except Exception:
            raise ValidationError("Fecha/hora de turno inválida")
        now = _dt.datetime.now()
        if now < turno_dt + _dt.timedelta(minutes=30):
            raise ValidationError("No se puede marcar Ausente antes de finalizado el horario del turno")
        aus = self._estado_repo.get_by_name("Ausente")
        return self.update(id_turno, {"id_estado_turno": aus.get("id_estado_turno")})

    def mark_reprogramado(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Reprogramado"):
            raise ValidationError(f"No se puede marcar como Reprogramado desde el estado {current}")
        reprog = self._estado_repo.get_by_name("Reprogramado")
        return self.update(id_turno, {"id_estado_turno": reprog.get("id_estado_turno")})

    def reprogramar_turno(self, id_turno: int, nueva_fecha: str, nueva_hora: str) -> int:
        orig = self.get_by_id(id_turno)
        if not orig:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = orig.get("estado") and orig.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Reprogramado"):
            raise ValidationError(f"No se puede reprogramar un turno desde el estado {current}")
        if ANTICIPACION_TURNO_HORAS > 0 and not can_schedule_after_hours(nueva_fecha, nueva_hora, hours=ANTICIPACION_TURNO_HORAS):
            raise ValidationError(f"Los turnos reprogramados deben solicitarse con al menos {ANTICIPACION_TURNO_HORAS} horas de anticipación")
        id_medico = orig.get("id_medico")
        horarios = self._horarios_medicos.list_horarios_for_medico(id_medico)
        if not medico_disponible(horarios, nueva_fecha, nueva_hora):
            raise ValidationError("El médico no está disponible en la nueva fecha/hora solicitada")
        
        turnos_existentes = self.repo.find_active_turnos_by_medico_and_fecha(id_medico, nueva_fecha)
        
        for turno_existente in turnos_existentes:
                if turno_existente["id_turno"] == id_turno:
                    continue  # Skip the current turno being reprogrammed
                hora_existente = turno_existente["hora"]
                if turnos_se_solapan(nueva_hora, hora_existente):
                    raise ConflictError(
                        f"Conflicto: el médico ya tiene un turno que se solapa con el horario solicitado. "
                        f"Los turnos tienen una duración de 30 minutos."
                    )
            
        reprog = self._estado_repo.get_by_name("Reprogramado")
        update_data = {
                "fecha": nueva_fecha,
                "hora": nueva_hora,
                "id_estado_turno": reprog.get("id_estado_turno"),
            }
        try:
            self.update(id_turno, update_data)
        except sqlite3.IntegrityError:
            # Unique index violation or other integrity error should be treated as a conflict
            raise ConflictError("Conflicto: el médico ya tiene un turno en la misma fecha/hora")
        return id_turno

    def atender_turno(self, id_turno: int) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Atendido"):
            raise ValidationError(f"No se puede marcar como Atendido desde el estado {current}")
        atendido = self._estado_repo.get_by_name("Atendido")
        return self.update(id_turno, {"id_estado_turno": atendido.get("id_estado_turno")})

    def finalizar_atencion(self, id_turno: int, receta_data: Optional[Dict[str, Any]] = None) -> int:
        t = self.get_by_id(id_turno)
        if not t:
            raise ValidationError(f"Turno {id_turno} no encontrado")
        current = t.get("estado") and t.get("estado").get("nombre")
        try:
            state = get_state(current)
        except Exception:
            raise ValidationError(f"Estado desconocido de turno: {current}")
        if not state.can_transition_to("Completado"):
            raise ValidationError(f"No se puede finalizar la atención desde el estado {current}")
        comp = self._estado_repo.get_by_name("Completado")
        updated = self.update(id_turno, {"id_estado_turno": comp.get("id_estado_turno")})
        if receta_data:
            from ..repositories.receta_repository import RecetaRepository

            receta_repo = RecetaRepository()
            receta_payload = dict(receta_data)
            receta_payload.setdefault("id_turno", id_turno)
            receta_payload.setdefault("id_paciente", t.get("id_paciente"))
            receta_payload.setdefault("id_medico", t.get("id_medico"))
            receta_repo.create(receta_payload)
        return updated
