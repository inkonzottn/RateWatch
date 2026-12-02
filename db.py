import sqlite3
from datetime import datetime

DB_PATH = "ratewatch.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset TEXT NOT NULL,
                source TEXT NOT NULL,
                value REAL NOT NULL,
                fetched_at TEXT NOT NULL
            )
        """)

    with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
            CREATE TABLE IF NOT EXISTS event_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def save_rate(rate):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO rates (asset, source, value, fetched_at) VALUES (?, ?, ?, ?)",
            (rate.asset, rate.source, rate.value, rate.fetched_at.isoformat()),
        )


def get_history(asset):
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT asset, source, value, fetched_at FROM rates WHERE asset = ? ORDER BY fetched_at",
            (asset,),
        ).fetchall()


def get_last_value(asset, source):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT value FROM rates WHERE asset = ? AND source = ? ORDER BY fetched_at DESC LIMIT 1",
            (asset, source),
        ).fetchone()
    return row[0] if row else None


def log_event(level, message):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO event_log (level, message, created_at) VALUES (?, ?, ?)",
            (level, message, datetime.now().isoformat()),
        )


def get_events(limit=10):
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT level, message, created_at FROM event_log ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()