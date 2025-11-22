from .base_sqlite_repository import SqliteRepository


class ProvinciaRepository(SqliteRepository):
    def __init__(self):
        super().__init__("provincias", id_column="id_provincia")
