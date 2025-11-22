from typing import List, Dict, Any

from .base_sqlite_repository import SqliteRepository


class PacienteRepository(SqliteRepository):
    def __init__(self):
        super().__init__("pacientes", id_column="id_paciente")

    def find_by_documento(self, nro_documento: str) -> List[Dict[str, Any]]:
        if isinstance(nro_documento, tuple) and len(nro_documento) == 2:
            nro, id_tipo = nro_documento
            sql = f"SELECT * FROM {self.table} WHERE nro_documento = ? AND id_tipo_documento = ?"
            cur = self.conn.execute(sql, (nro, id_tipo))
            return [dict(r) for r in cur.fetchall()]
        else:
            sql = f"SELECT * FROM {self.table} WHERE nro_documento = ?"
            cur = self.conn.execute(sql, (nro_documento,))
            return [dict(r) for r in cur.fetchall()]

    def find_by_documento_and_tipo(self, nro_documento: str, id_tipo_documento: int) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {self.table} WHERE nro_documento = ? AND id_tipo_documento = ?"
        cur = self.conn.execute(sql, (nro_documento, id_tipo_documento))
        return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, id_value: int) -> Dict[str, Any]:
        """Return paciente enriched with tipo_documento, localidad and provincia names."""
        sql = """
        SELECT p.*, td.nombre AS tipo_documento, l.nombre AS localidad, prov.nombre AS provincia
        FROM pacientes p
        LEFT JOIN tipo_documentos td ON td.id_tipo_documento = p.id_tipo_documento
        LEFT JOIN localidades l ON l.id_localidad = p.id_localidad
        LEFT JOIN provincias prov ON prov.id_provincia = l.id_provincia
        WHERE p.id_paciente = ?
        """
        cur = self.conn.execute(sql, (id_value,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_all(self, page: int = 1, per_page: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        def _build_where(filters_map: Dict[str, Any]):
            allowed = {
                "id_paciente": "p.id_paciente",
                "nombre": "p.nombre",
                "apellido": "p.apellido",
                "nro_documento": "p.nro_documento",
                "id_tipo_documento": "p.id_tipo_documento",
                "id_localidad": "p.id_localidad",
                "id_provincia": "l.id_provincia",
                "email": "p.email",
            }
            like_fields = {"nombre", "apellido", "nro_documento", "email"}
            
            clauses = []
            params: List[Any] = []
            
            if filters_map and "nombre" in filters_map and "apellido" in filters_map:
                if filters_map["nombre"] == filters_map["apellido"]:
                    search_term = filters_map["nombre"]
                    clauses.append("(p.nombre LIKE ? OR p.apellido LIKE ?)")
                    params.extend([f"%{search_term}%", f"%{search_term}%"])
                    for k, v in filters_map.items():
                        if k in ("nombre", "apellido"):
                            continue
                        expr = allowed.get(k)
                        if expr is None:
                            continue
                        if k in like_fields:
                            clauses.append(f"{expr} LIKE ?")
                            params.append(f"%{v}%")
                        else:
                            clauses.append(f"{expr} = ?")
                            params.append(v)
                else:
                    for k, v in filters_map.items():
                        expr = allowed.get(k)
                        if expr is None:
                            continue
                        if k in like_fields:
                            clauses.append(f"{expr} LIKE ?")
                            params.append(f"%{v}%")
                        else:
                            clauses.append(f"{expr} = ?")
                            params.append(v)
            else:
                for k, v in (filters_map or {}).items():
                    expr = allowed.get(k)
                    if expr is None:
                        continue
                    if k in like_fields:
                        clauses.append(f"{expr} LIKE ?")
                        params.append(f"%{v}%")
                    else:
                        clauses.append(f"{expr} = ?")
                        params.append(v)
            
            where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
            return where_sql, params

        if page < 1:
            page = 1
        offset = (page - 1) * per_page
        base_sql = """
        SELECT p.*, td.nombre AS tipo_documento, l.nombre AS localidad, prov.nombre AS provincia
        FROM pacientes p
        LEFT JOIN tipo_documentos td ON td.id_tipo_documento = p.id_tipo_documento
        LEFT JOIN localidades l ON l.id_localidad = p.id_localidad
        LEFT JOIN provincias prov ON prov.id_provincia = l.id_provincia
        """
        where_sql, params = _build_where(filters)
        sql = base_sql + f"\n{where_sql}\nORDER BY p.apellido, p.nombre\nLIMIT ? OFFSET ?"
        cur = self.conn.execute(sql, tuple(params) + (per_page, offset))
        return [dict(r) for r in cur.fetchall()]

    def count(self, filters: Dict[str, Any] = None) -> int:
        def _build_where(filters_map: Dict[str, Any]):
            allowed = {
                "id_paciente": "p.id_paciente",
                "nombre": "p.nombre",
                "apellido": "p.apellido",
                "nro_documento": "p.nro_documento",
                "id_tipo_documento": "p.id_tipo_documento",
                "id_localidad": "p.id_localidad",
                "id_provincia": "l.id_provincia",
                "email": "p.email",
            }
            clauses = []
            params: List[Any] = []
            for k, v in (filters_map or {}).items():
                expr = allowed.get(k)
                if expr is None:
                    continue
                clauses.append(f"{expr} = ?")
                params.append(v)
            where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
            return where_sql, params

        base_sql = "SELECT COUNT(*) FROM pacientes p LEFT JOIN localidades l ON l.id_localidad = p.id_localidad"
        where_sql, params = _build_where(filters)
        sql = base_sql + f" {where_sql}"
        cur = self.conn.execute(sql, tuple(params))
        return cur.fetchone()[0]
