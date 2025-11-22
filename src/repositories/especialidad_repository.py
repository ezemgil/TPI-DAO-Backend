from .base_sqlite_repository import SqliteRepository


class EspecialidadRepository(SqliteRepository):
    def __init__(self):
        super().__init__("especialidades", id_column="id_especialidad")

    def count(self) -> int:
        """Count total especialidades."""
        sql = f"SELECT COUNT(*) FROM {self.table}"
        cur = self.conn.execute(sql)
        return cur.fetchone()[0]
