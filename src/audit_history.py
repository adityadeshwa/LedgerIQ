
import sqlite3
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ledgeriq.db"


def initialize_audit_history():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                audit_date TEXT NOT NULL,
                module_name TEXT NOT NULL,
                total_records INTEGER NOT NULL,
                flagged_records INTEGER NOT NULL,
                passed_records INTEGER NOT NULL
            )
        """)


def save_audit_run(
    module_name,
    total_records,
    flagged_records
):

    initialize_audit_history()

    passed_records = total_records - flagged_records

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            INSERT INTO audit_history (
                audit_date,
                module_name,
                total_records,
                flagged_records,
                passed_records
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            module_name,
            total_records,
            flagged_records,
            passed_records
        ))


def get_audit_history(module_name=None):

    initialize_audit_history()

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        if module_name and module_name != "All Modules":

            rows = conn.execute("""
                SELECT * FROM audit_history
                WHERE module_name = ?
                ORDER BY id DESC
            """, (module_name,)).fetchall()

        else:

            rows = conn.execute("""
                SELECT * FROM audit_history
                ORDER BY id DESC
            """).fetchall()

    return [dict(row) for row in rows]

