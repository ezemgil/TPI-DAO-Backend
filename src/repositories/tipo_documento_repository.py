from .base_sqlite_repository import SqliteRepository


class TipoDocumentoRepository(SqliteRepository):
    def __init__(self):
        super().__init__("tipo_documentos", id_column="id_tipo_documento")
