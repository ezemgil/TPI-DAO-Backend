import sqlite3
import threading
import os
from typing import Optional

from src.config import DATABASE_PATH

_DB_PATH = DATABASE_PATH
if not os.path.isabs(_DB_PATH):
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    _DB_PATH = os.path.abspath(os.path.join(project_root, os.path.normpath(_DB_PATH)))


class DBConnectionSingleton:
    _instance: Optional[sqlite3.Connection] = None
    _lock = threading.Lock()

    @classmethod
    def get_connection(cls) -> sqlite3.Connection:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)
                    conn.row_factory = sqlite3.Row
                    cls._instance = conn
        return cls._instance


def get_connection() -> sqlite3.Connection:
    return DBConnectionSingleton.get_connection()


def get_db_path() -> str:
    return _DB_PATH
