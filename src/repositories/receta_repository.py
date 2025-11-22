from typing import Dict, Any, List

from .base_sqlite_repository import SqliteRepository


class RecetaRepository(SqliteRepository):
    def __init__(self):
        super().__init__("recetas", id_column="id_receta")
        from .paciente_repository import PacienteRepository
        from .medico_repository import MedicoRepository
        from .turno_repository import TurnoRepository

        self._paciente_repo = PacienteRepository()
        self._medico_repo = MedicoRepository()
        self._turno_repo = TurnoRepository()

    def _attach_related(self, row: Dict[str, Any]) -> Dict[str, Any]:
        if not row:
            return row
        out = dict(row)
        pid = out.get("id_paciente")
        mid = out.get("id_medico")
        tid = out.get("id_turno")
        out["paciente"] = self._paciente_repo.get_by_id(pid) if pid is not None else None
        out["medico"] = self._medico_repo.get_by_id(mid) if mid is not None else None
        out["turno"] = self._turno_repo.get_by_id(tid) if tid is not None else None
        return out

    def get_by_id(self, id_value: int):
        sql = f"SELECT * FROM {self.table} WHERE id_receta = ?"
        cur = self.conn.execute(sql, (id_value,))
        row = cur.fetchone()
        return self._attach_related(dict(row)) if row else None

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None):
        if page < 1:
            page = 1
        offset = (page - 1) * per_page

        base_sql = f"SELECT r.* , t.fecha as turno_fecha, t.hora as turno_hora FROM {self.table} r LEFT JOIN turnos t ON r.id_turno = t.id_turno"
        allowed = {
            "id_receta": "r.id_receta",
            "id_paciente": "r.id_paciente",
            "id_medico": "r.id_medico",
            "id_turno": "r.id_turno",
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
        sql = f"{base_sql} {where_sql} ORDER BY t.fecha DESC, t.hora DESC, r.id_receta DESC LIMIT ? OFFSET ?"
        cur = self.conn.execute(sql, tuple(params) + (per_page, offset))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_related(r) for r in rows]
