import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "adss.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()

    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
                CHECK(role IN ('admin', 'operator')),
            active INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            expiry TEXT NOT NULL,
            revoked INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            actor_id INTEGER,
            action TEXT NOT NULL,
            outcome TEXT NOT NULL,
            metadata TEXT,
            FOREIGN KEY(actor_id) REFERENCES users(id)
        );
        """)

        conn.commit()
        print("DATABASE CREATED SUCCESSFULLY")

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()

from datetime import datetime, timezone

def record_audit(actor_id, action, outcome, metadata=None):
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO audit
            (timestamp, actor_id, action, outcome, metadata)
            VALUES (?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                actor_id,
                action,
                outcome,
                metadata
            )
        )
        conn.commit()
    finally:
        conn.close()



def find_actor_id(username):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        return row[0] if row else None
    finally:
        conn.close()

