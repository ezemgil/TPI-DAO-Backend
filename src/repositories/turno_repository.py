from typing import List, Dict, Any, Optional

from .base_sqlite_repository import SqliteRepository
from .paciente_repository import PacienteRepository
from .medico_repository import MedicoRepository
from .estado_turno_repository import EstadoTurnoRepository
from .especialidad_repository import EspecialidadRepository


class TurnoRepository(SqliteRepository):
    def __init__(self):
        super().__init__("turnos", id_column="id_turno")
        self._paciente_repo = PacienteRepository()
        self._medico_repo = MedicoRepository()
        self._estado_repo = EstadoTurnoRepository()
        self._especialidad_repo = EspecialidadRepository()

    def _attach_related(self, row: Dict[str, Any]) -> Dict[str, Any]:
        if not row:
            return row
        out = dict(row)
        pid = out.get("id_paciente")
        mid = out.get("id_medico")
        eid = out.get("id_estado_turno")
        sid = out.get("id_especialidad")
        out["paciente"] = self._paciente_repo.get_by_id(pid) if pid is not None else None
        out["medico"] = self._medico_repo.get_by_id(mid) if mid is not None else None
        out["estado"] = self._estado_repo.get_by_id(eid) if eid is not None else None
        out["especialidad"] = self._especialidad_repo.get_by_id(sid) if sid is not None else None
        return out

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        row = super().get_by_id(id_value)
        return self._attach_related(row) if row is not None else None

    def find_by_paciente(self, id_paciente: int) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {self.table} WHERE id_paciente = ?"
        cur = self.conn.execute(sql, (id_paciente,))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_related(r) for r in rows]

    def find_by_medico(self, id_medico: int) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {self.table} WHERE id_medico = ?"
        cur = self.conn.execute(sql, (id_medico,))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_related(r) for r in rows]

    def find_active_turnos_by_medico_and_fecha(self, id_medico: int, fecha: str) -> List[Dict[str, Any]]:
        sql = f"""
            SELECT * FROM {self.table} 
            WHERE id_medico = ? AND fecha = ? 
            AND id_estado_turno IN (
                SELECT id_estado_turno FROM estados_turno 
                WHERE nombre NOT IN ('Cancelado', 'Ausente', 'Atendido', 'Completado')
            )
        """
        cur = self.conn.execute(sql, (id_medico, fecha))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_related(r) for r in rows]

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        if page < 1:
            page = 1
        offset = (page - 1) * per_page

        base_sql = f"SELECT * FROM {self.table}"
        allowed = {
            "id_turno": "id_turno",
            "id_paciente": "id_paciente",
            "id_medico": "id_medico",
            "id_estado_turno": "id_estado_turno",
            "fecha": "fecha",
        }
        clauses = []
        params = []
        for k, v in (filters or {}).items():
            expr = allowed.get(k)
            if expr is None:
                continue
            clauses.append(f"{expr} = ?")
            params.append(v)

        where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"{base_sql} {where_sql} ORDER BY fecha, hora LIMIT ? OFFSET ?"
        cur = self.conn.execute(sql, tuple(params) + (per_page, offset))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_related(r) for r in rows]

    def count(self, filters: Dict[str, Any] = None) -> int:
        base_sql = f"SELECT COUNT(*) FROM {self.table}"
        allowed = {
            "id_turno": "id_turno",
            "id_paciente": "id_paciente",
            "id_medico": "id_medico",
            "id_estado_turno": "id_estado_turno",
            "fecha": "fecha",
        }
        clauses = []
        params = []
        for k, v in (filters or {}).items():
            expr = allowed.get(k)
            if expr is None:
                continue
            clauses.append(f"{expr} = ?")
            params.append(v)

        where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"{base_sql} {where_sql}"
        cur = self.conn.execute(sql, tuple(params))
        return cur.fetchone()[0]
