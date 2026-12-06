import sqlite3
import uuid
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "civicflow.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                location TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                priority TEXT NOT NULL DEFAULT 'Low',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(complaints)").fetchall()
        }

        if "priority" not in columns:
            conn.execute(
                "ALTER TABLE complaints ADD COLUMN priority TEXT NOT NULL DEFAULT 'Low'"
            )
        if "created_at" not in columns:
            conn.execute(
                "ALTER TABLE complaints ADD COLUMN created_at TEXT"
            )
            conn.execute(
                "UPDATE complaints SET created_at = CURRENT_TIMESTAMP "
                "WHERE created_at IS NULL"
            )


def save_complaint(name, location, category, description, priority):
    complaint_id = "CIVIC-" + uuid.uuid4().hex[:8].upper()

    with connect_db() as conn:
        conn.execute("""
            INSERT INTO complaints
                (complaint_id, name, location, category, description, status, priority, created_at)
            VALUES (?, ?, ?, ?, ?, 'Pending', ?, CURRENT_TIMESTAMP)
        """, (
            complaint_id,
            name.strip(),
            location.strip(),
            category,
            description.strip(),
            priority,
        ))

    return complaint_id


def get_all_complaints():
    with connect_db() as conn:
        return conn.execute(
            "SELECT * FROM complaints ORDER BY created_at DESC"
        ).fetchall()


def get_overdue_complaints():
    with connect_db() as conn:
        return conn.execute("""
            SELECT * FROM complaints
            WHERE LOWER(TRIM(status)) != 'resolved'
              AND datetime(created_at) <= datetime('now', '-24 hours')
            ORDER BY created_at ASC
        """).fetchall()


def update_complaint_status(complaint_id, new_status):
    allowed_statuses = {"Pending", "In Progress", "Resolved"}
    if new_status not in allowed_statuses:
        return False

    with connect_db() as conn:
        cursor = conn.execute(
            "UPDATE complaints SET status = ? WHERE complaint_id = ?",
            (new_status, complaint_id.strip()),
        )
        return cursor.rowcount > 0


def get_complaint_by_id(complaint_id):
    with connect_db() as conn:
        return conn.execute(
            "SELECT * FROM complaints WHERE complaint_id = ?",
            (complaint_id.strip(),),
        ).fetchone()