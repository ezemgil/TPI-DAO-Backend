from .base_sqlite_repository import SqliteRepository


class EstadoTurnoRepository(SqliteRepository):
    def __init__(self):
        super().__init__("estados_turno", id_column="id_estado_turno")

    def get_by_name(self, nombre: str) -> dict | None:
        sql = f"SELECT * FROM {self.table} WHERE nombre = ?"
        cur = self.conn.execute(sql, (nombre,))
        row = cur.fetchone()
        return dict(row) if row else None
