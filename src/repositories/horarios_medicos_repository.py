from typing import List, Dict, Any

from .base_sqlite_repository import SqliteRepository
from src.models.relations.horario_medico import HorarioMedico


class HorariosMedicosRepository:
    def __init__(self):
        self.conn = SqliteRepository("horarios", "id_horario").conn
        self.table = "horarios_medicos"

    def add(self, medico_id: int, horario_id: int) -> None:
        sql = f"INSERT OR IGNORE INTO {self.table} (id_medico, id_horario) VALUES (?, ?)"
        self.conn.execute(sql, (medico_id, horario_id))
        self.conn.commit()

    def remove(self, medico_id: int, horario_id: int) -> int:
        sql = f"DELETE FROM {self.table} WHERE id_medico = ? AND id_horario = ?"
        cur = self.conn.execute(sql, (medico_id, horario_id))
        self.conn.commit()
        return cur.rowcount

    def list_horarios_for_medico(self, medico_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT h.* FROM horarios h JOIN horarios_medicos hm ON h.id_horario = hm.id_horario WHERE hm.id_medico = ?"
        cur = self.conn.execute(sql, (medico_id,))
        return [dict(r) for r in cur.fetchall()]

    def list_medicos_for_horario(self, horario_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT m.* FROM medicos m JOIN horarios_medicos hm ON m.id_medico = hm.id_medico WHERE hm.id_horario = ?"
        cur = self.conn.execute(sql, (horario_id,))
        return [dict(r) for r in cur.fetchall()]

    def add_many(self, medico_id: int, horario_ids: list[int]) -> List[int]:
        if not horario_ids:
            return []
        cur = self.conn.execute("SELECT id_horario FROM horarios_medicos WHERE id_medico = ?", (medico_id,))
        existing = {row[0] for row in cur.fetchall()}
        to_add = [h for h in horario_ids if h not in existing]
        added: list[int] = []
        try:
            if to_add:
                sql = f"INSERT OR IGNORE INTO {self.table} (id_medico, id_horario) VALUES (?, ?)"
                params = [(medico_id, h) for h in to_add]
                self.conn.executemany(sql, params)
                self.conn.commit()
                added = to_add
        except Exception:
            self.conn.rollback()
            raise
        return added

    def remove_many(self, medico_id: int, horario_ids: list[int]) -> int:
        if not horario_ids:
            return 0
        total_deleted = 0
        try:
            sql = f"DELETE FROM {self.table} WHERE id_medico = ? AND id_horario = ?"
            params = [(medico_id, h) for h in horario_ids]
            for p in params:
                cur = self.conn.execute(sql, p)
                total_deleted += cur.rowcount
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return total_deleted

    def list_associations_for_medico(self, medico_id: int) -> List[HorarioMedico]:
        sql = f"SELECT id_medico, id_horario FROM {self.table} WHERE id_medico = ?"
        cur = self.conn.execute(sql, (medico_id,))
        return [HorarioMedico.from_row((r[0], r[1])) for r in cur.fetchall()]

    def list_associations_for_horario(self, horario_id: int) -> List[HorarioMedico]:
        sql = f"SELECT id_medico, id_horario FROM {self.table} WHERE id_horario = ?"
        cur = self.conn.execute(sql, (horario_id,))
        return [HorarioMedico.from_row((r[0], r[1])) for r in cur.fetchall()]
