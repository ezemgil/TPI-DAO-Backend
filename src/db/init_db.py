import os
import sqlite3
import sys
from typing import Optional

# Add the project root to the path so we can import from src
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.db.connection import get_db_path


def _read_sql_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def initialize_database() -> None:
    db_path = get_db_path()
    db_dir = os.path.dirname(db_path)
    if not os.path.isdir(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    if os.path.exists(db_path) and os.path.getsize(db_path) > 0:
        # _ensure_indexes(db_path)
        _migrate_database(db_path)
        return

    schema_file = os.path.join(os.path.dirname(__file__), "schema.sql")
    seed_file = os.path.join(os.path.dirname(__file__), "seed.sql")

    schema_sql: Optional[str] = None
    seed_sql: Optional[str] = None
    if os.path.exists(schema_file):
        schema_sql = _read_sql_file(schema_file)
    else:
        raise FileNotFoundError(f"schema.sql not found at {schema_file}")

    if os.path.exists(seed_file):
        seed_sql = _read_sql_file(seed_file)
    else:
        seed_sql = None

    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        if schema_sql:
            cur.executescript(schema_sql)
        if seed_sql:
            cur.executescript(seed_sql)
        conn.commit()
        # _ensure_indexes(db_path)
        _migrate_database(db_path)
    finally:
        conn.close()


def _migrate_database(db_path: str) -> None:
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        # Check if id_especialidad column exists in turnos
        cur.execute("PRAGMA table_info(turnos)")
        columns = [row[1] for row in cur.fetchall()]
        if 'id_especialidad' not in columns:
            # Add the column
            cur.execute("ALTER TABLE turnos ADD COLUMN id_especialidad INTEGER NOT NULL DEFAULT 1")
            # For existing records, set id_especialidad to the first especialidad of the medico
            cur.execute("""
                UPDATE turnos 
                SET id_especialidad = (
                    SELECT COALESCE(me.id_especialidad, 1)
                    FROM medicos_especialidades me
                    WHERE me.id_medico = turnos.id_medico
                    LIMIT 1
                )
                WHERE id_especialidad = 1
            """)
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
