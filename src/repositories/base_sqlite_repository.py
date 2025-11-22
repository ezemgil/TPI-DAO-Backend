import re
import sqlite3
from typing import Any, Dict, List, Optional

from .repository import BaseRepository
from ..db.connection import get_connection
from src.utils.validators import validate_identifier


class SqliteRepository(BaseRepository):
    def __init__(self, table: str, id_column: str):
        validate_identifier(table)
        validate_identifier(id_column)
        self._table = table
        self._id_column = id_column
        self.conn: sqlite3.Connection = get_connection()

    @property
    def table(self) -> str:
        return self._table

    @property
    def id_column(self) -> str:
        return self._id_column

    def _row_to_dict(self, row: Optional[sqlite3.Row]) -> Optional[Dict[str, Any]]:
        return dict(row) if row is not None else None

    def get_by_id(self, id_value: Any) -> Optional[Dict[str, Any]]:
        sql = f"SELECT * FROM {self.table} WHERE {self.id_column} = ?"
        cur = self.conn.execute(sql, (id_value,))
        return self._row_to_dict(cur.fetchone())

    def get_all(self, page: int = 1, per_page: int = 10) -> List[Dict[str, Any]]:
        if page < 1:
            page = 1
        offset = (page - 1) * per_page
        sql = f"SELECT * FROM {self.table} LIMIT ? OFFSET ?"
        cur = self.conn.execute(sql, (per_page, offset))
        return [self._row_to_dict(r) for r in cur.fetchall()]

    def create(self, data: Dict[str, Any]) -> int:
        if not data:
            raise ValueError("los datos deben contener al menos una columna")
        columns = []
        placeholders = []
        values = []
        for k, v in data.items():
            validate_identifier(k)
            columns.append(k)
            placeholders.append("?")
            values.append(v)
        cols_sql = ", ".join(columns)
        placeholders_sql = ", ".join(placeholders)
        sql = f"INSERT INTO {self.table} ({cols_sql}) VALUES ({placeholders_sql})"
        cur = self.conn.execute(sql, tuple(values))
        self.conn.commit()
        return cur.lastrowid

    def update(self, id_value: Any, data: Dict[str, Any]) -> int:
        if not data:
            raise ValueError("los datos deben contener al menos una columna")
        set_parts = []
        values = []
        for k, v in data.items():
            validate_identifier(k)
            set_parts.append(f"{k} = ?")
            values.append(v)
        values.append(id_value)
        set_sql = ", ".join(set_parts)
        sql = f"UPDATE {self.table} SET {set_sql} WHERE {self.id_column} = ?"
        cur = self.conn.execute(sql, tuple(values))
        self.conn.commit()
        return cur.rowcount

    def delete(self, id_value: Any) -> int:
        sql = f"DELETE FROM {self.table} WHERE {self.id_column} = ?"
        cur = self.conn.execute(sql, (id_value,))
        self.conn.commit()
        return cur.rowcount
