from typing import List, Dict, Any

from .base_sqlite_repository import SqliteRepository


class MedicoRepository(SqliteRepository):
    def __init__(self):
        super().__init__("medicos", id_column="id_medico")

    def find_by_matricula(self, matricula: str) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {self.table} WHERE matricula = ?"
        cur = self.conn.execute(sql, (matricula,))
        return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, id_value: int) -> Dict[str, Any]:
        """Return medico with localidad, provincia and a comma-separated especialidades list."""
        sql = """
        SELECT m.*, l.nombre AS localidad, p.nombre AS provincia, GROUP_CONCAT(es.nombre, ', ') AS especialidades
        FROM medicos m
        LEFT JOIN localidades l ON l.id_localidad = m.id_localidad
        LEFT JOIN provincias p ON p.id_provincia = l.id_provincia
        LEFT JOIN medicos_especialidades me ON me.id_medico = m.id_medico
        LEFT JOIN especialidades es ON es.id_especialidad = me.id_especialidad
        WHERE m.id_medico = ?
        GROUP BY m.id_medico
        """
        cur = self.conn.execute(sql, (id_value,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        if page < 1:
            page = 1
        offset = (page - 1) * per_page

        base_sql = """
        SELECT m.*, l.nombre AS localidad, p.nombre AS provincia, GROUP_CONCAT(es.nombre, ', ') AS especialidades
        FROM medicos m
        LEFT JOIN localidades l ON l.id_localidad = m.id_localidad
        LEFT JOIN provincias p ON p.id_provincia = l.id_provincia
        LEFT JOIN medicos_especialidades me ON me.id_medico = m.id_medico
        LEFT JOIN especialidades es ON es.id_especialidad = me.id_especialidad
        """

        allowed = {
            "id_medico": "m.id_medico",
            "nombre": "m.nombre",
            "apellido": "m.apellido",
            "matricula": "m.matricula",
            "id_localidad": "m.id_localidad",
            "img_url": "m.img_url",
            "biografia": "m.biografia",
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
        sql = base_sql + f"\n{where_sql}\nGROUP BY m.id_medico\nORDER BY m.apellido, m.nombre\nLIMIT ? OFFSET ?"
        cur = self.conn.execute(sql, tuple(params) + (per_page, offset))
        return [dict(r) for r in cur.fetchall()]

    def count(self, filters: Dict[str, Any] = None) -> int:
        """Count total medicos, optionally filtered."""
        allowed = {
            "id_medico": "m.id_medico",
            "nombre": "m.nombre",
            "apellido": "m.apellido",
            "matricula": "m.matricula",
            "id_localidad": "m.id_localidad",
            "img_url": "m.img_url",
            "biografia": "m.biografia",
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
        sql = f"SELECT COUNT(DISTINCT m.id_medico) FROM medicos m {where_sql}"
        cur = self.conn.execute(sql, tuple(params))
        return cur.fetchone()[0]
