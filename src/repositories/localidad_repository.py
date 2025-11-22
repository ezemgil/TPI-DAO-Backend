from typing import Any, Dict, List, Optional

from .base_sqlite_repository import SqliteRepository
from ..db.connection import get_connection


class LocalidadRepository(SqliteRepository):
    def __init__(self):
        super().__init__("localidades", id_column="id_localidad")
        self.conn = get_connection()

    def _attach_provincia(self, row: Dict[str, Any]) -> Dict[str, Any]:
        if not row:
            return row
        provincia = None
        if "id_provincia" in row and "provincia_nombre" in row:
            provincia = {
                "id_provincia": row.get("id_provincia"),
                "nombre": row.get("provincia_nombre"),
            }
        else:
            pid = row.get("id_provincia")
            if pid is not None:
                cur = self.conn.execute(
                    "SELECT id_provincia, nombre FROM provincias WHERE id_provincia = ?",
                    (pid,),
                )
                prow = cur.fetchone()
                provincia = dict(prow) if prow is not None else None
        if "provincia_nombre" in row:
            row.pop("provincia_nombre")
        row["provincia"] = provincia
        return row

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        sql = (
            "SELECT l.id_localidad, l.nombre, l.id_provincia, p.nombre as provincia_nombre "
            "FROM localidades l JOIN provincias p ON l.id_provincia = p.id_provincia "
            "WHERE l.id_localidad = ?"
        )
        cur = self.conn.execute(sql, (id_value,))
        row = cur.fetchone()
        result = dict(row) if row is not None else None
        return self._attach_provincia(result)

    def get_all(self, page: int = 1, per_page: int = 10) -> List[Dict[str, Any]]:
        if page < 1:
            page = 1
        offset = (page - 1) * per_page
        sql = (
            "SELECT l.id_localidad, l.nombre, l.id_provincia, p.nombre as provincia_nombre "
            "FROM localidades l JOIN provincias p ON l.id_provincia = p.id_provincia "
            "LIMIT ? OFFSET ?"
        )
        cur = self.conn.execute(sql, (per_page, offset))
        rows = [dict(r) for r in cur.fetchall()]
        return [self._attach_provincia(r) for r in rows]
