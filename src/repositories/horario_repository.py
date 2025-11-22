from .base_sqlite_repository import SqliteRepository


class HorarioRepository(SqliteRepository):
    def __init__(self):
        super().__init__("horarios", id_column="id_horario")
