from typing import List, Dict, Any

from .base_sqlite_repository import SqliteRepository
from src.models.relations.medico_especialidad import MedicoEspecialidad


class MedicosEspecialidadesRepository:
    def __init__(self):
        self.conn = SqliteRepository("especialidades", "id_especialidad").conn
        self.table = "medicos_especialidades"

    def add(self, medico_id: int, especialidad_id: int) -> None:
        sql = f"INSERT OR IGNORE INTO {self.table} (id_medico, id_especialidad) VALUES (?, ?)"
        self.conn.execute(sql, (medico_id, especialidad_id))
        self.conn.commit()

    def remove(self, medico_id: int, especialidad_id: int) -> int:
        sql = f"DELETE FROM {self.table} WHERE id_medico = ? AND id_especialidad = ?"
        cur = self.conn.execute(sql, (medico_id, especialidad_id))
        self.conn.commit()
        return cur.rowcount

    def list_especialidades_for_medico(self, medico_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT e.* FROM especialidades e JOIN medicos_especialidades me ON e.id_especialidad = me.id_especialidad WHERE me.id_medico = ?"
        cur = self.conn.execute(sql, (medico_id,))
        return [dict(r) for r in cur.fetchall()]

    def list_medicos_for_especialidad(self, especialidad_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT m.* FROM medicos m JOIN medicos_especialidades me ON m.id_medico = me.id_medico WHERE me.id_especialidad = ?"
        cur = self.conn.execute(sql, (especialidad_id,))
        return [dict(r) for r in cur.fetchall()]

    def add_many(self, medico_id: int, especialidad_ids: list[int]) -> List[int]:
        if not especialidad_ids:
            return []
        cur = self.conn.execute("SELECT id_especialidad FROM medicos_especialidades WHERE id_medico = ?", (medico_id,))
        existing = {row[0] for row in cur.fetchall()}
        to_add = [e for e in especialidad_ids if e not in existing]
        added: list[int] = []
        try:
            if to_add:
                sql = f"INSERT OR IGNORE INTO {self.table} (id_medico, id_especialidad) VALUES (?, ?)"
                params = [(medico_id, e) for e in to_add]
                self.conn.executemany(sql, params)
                self.conn.commit()
                added = to_add
        except Exception:
            self.conn.rollback()
            raise
        return added

    def remove_many(self, medico_id: int, especialidad_ids: list[int]) -> int:
        if not especialidad_ids:
            return 0
        total_deleted = 0
        try:
            sql = f"DELETE FROM {self.table} WHERE id_medico = ? AND id_especialidad = ?"
            params = [(medico_id, e) for e in especialidad_ids]
            for p in params:
                cur = self.conn.execute(sql, p)
                total_deleted += cur.rowcount
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return total_deleted

    def list_associations_for_medico(self, medico_id: int) -> List[MedicoEspecialidad]:
        sql = f"SELECT id_medico, id_especialidad FROM {self.table} WHERE id_medico = ?"
        cur = self.conn.execute(sql, (medico_id,))
        return [MedicoEspecialidad.from_row((r[0], r[1])) for r in cur.fetchall()]

    def list_associations_for_especialidad(self, especialidad_id: int) -> List[MedicoEspecialidad]:
        sql = f"SELECT id_medico, id_especialidad FROM {self.table} WHERE id_especialidad = ?"
        cur = self.conn.execute(sql, (especialidad_id,))
        return [MedicoEspecialidad.from_row((r[0], r[1])) for r in cur.fetchall()]
