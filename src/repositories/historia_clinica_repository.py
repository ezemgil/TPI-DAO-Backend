from typing import Dict, Any, List

from .base_sqlite_repository import SqliteRepository


class HistoriaClinicaRepository(SqliteRepository):
    def __init__(self):
        super().__init__("historias_clinicas", id_column="id_historia_clinica")
        from .paciente_repository import PacienteRepository

        self._paciente_repo = PacienteRepository()

    def _attach_related(self, row: Dict[str, Any]) -> Dict[str, Any]:
        if not row:
            return row
        out = dict(row)
        pid = out.get("id_paciente")
        out["paciente"] = self._paciente_repo.get_by_id(pid) if pid is not None else None
        return out

    def get_by_id(self, id_value: int, id_paciente: int = None):
        sql = f"SELECT * FROM {self.table} WHERE id_historia_clinica = ?"
        cur = self.conn.execute(sql, (id_value,))
        row = cur.fetchone()
        if not row:
            return None
        out = dict(row)
        if id_paciente is not None and out.get("id_paciente") != id_paciente:
            return None
        return self._attach_related(out)

    def get_all(self, page: int = 1, per_page: int = 10, id_paciente: int = None):
        if page < 1:
            page = 1
        offset = (page - 1) * per_page
        
        if id_paciente is not None:
            count_sql = f"SELECT COUNT(*) as total FROM {self.table} WHERE id_paciente = ?"
            count_cur = self.conn.execute(count_sql, (id_paciente,))
        else:
            count_sql = f"SELECT COUNT(*) as total FROM {self.table}"
            count_cur = self.conn.execute(count_sql)
        total = count_cur.fetchone()["total"]
        
        if id_paciente is not None:
            sql = f"SELECT * FROM {self.table} WHERE id_paciente = ? ORDER BY fecha DESC LIMIT ? OFFSET ?"
            cur = self.conn.execute(sql, (id_paciente, per_page, offset))
        else:
            sql = f"SELECT * FROM {self.table} ORDER BY fecha DESC LIMIT ? OFFSET ?"
            cur = self.conn.execute(sql, (per_page, offset))
        rows = [dict(r) for r in cur.fetchall()]
        items = [self._attach_related(r) for r in rows]
        
        import math
        return {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": math.ceil(total / per_page) if per_page > 0 else 0
        }
