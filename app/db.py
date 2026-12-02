import sqlite3
from datetime import datetime

DB_PATH = "ratewatch.db"
DEFAULT_QUOTE = "UAH"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                chat_id INTEGER PRIMARY KEY,
                default_quote TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                chat_id INTEGER NOT NULL,
                asset TEXT NOT NULL,
                threshold_pct REAL NOT NULL,
                last_value REAL,
                last_alert_at TEXT,
                PRIMARY KEY (chat_id, asset)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS event_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS digests (
                chat_id INTEGER NOT NULL,
                asset TEXT NOT NULL,
                interval_hours REAL NOT NULL,
                last_sent_at TEXT,
                PRIMARY KEY (chat_id, asset)
            )
        """)


def set_default(chat_id, quote):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO user_settings (chat_id, default_quote) VALUES (?, ?)",
            (chat_id, quote),
        )
        conn.execute(
            "UPDATE subscriptions SET last_value = NULL WHERE chat_id = ?",
            (chat_id,),
        )


def get_default(chat_id):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT default_quote FROM user_settings WHERE chat_id = ?", (chat_id,)
        ).fetchone()
    return row[0] if row else DEFAULT_QUOTE


def add_subscription(chat_id, asset, threshold_pct):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO subscriptions (chat_id, asset, threshold_pct) VALUES (?, ?, ?)",
            (chat_id, asset, threshold_pct),
        )


def remove_subscription(chat_id, asset):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM subscriptions WHERE chat_id = ? AND asset = ?",
            (chat_id, asset),
        )


def get_subscriptions(chat_id=None):
    with sqlite3.connect(DB_PATH) as conn:
        if chat_id is None:
            return conn.execute(
                "SELECT chat_id, asset, threshold_pct, last_value, last_alert_at FROM subscriptions"
            ).fetchall()
        return conn.execute(
            "SELECT chat_id, asset, threshold_pct, last_value, last_alert_at FROM subscriptions WHERE chat_id = ?",
            (chat_id,),
        ).fetchall()


def update_last_value(chat_id, asset, value, alerted=False):
    with sqlite3.connect(DB_PATH) as conn:
        if alerted:
            conn.execute(
                "UPDATE subscriptions SET last_value = ?, last_alert_at = ? WHERE chat_id = ? AND asset = ?",
                (value, datetime.now().isoformat(), chat_id, asset),
            )
        else:
            conn.execute(
                "UPDATE subscriptions SET last_value = ? WHERE chat_id = ? AND asset = ?",
                (value, chat_id, asset),
            )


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


def add_digest(chat_id, asset, interval_hours):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO digests (chat_id, asset, interval_hours) VALUES (?, ?, ?)",
            (chat_id, asset, interval_hours),
        )


def remove_digest(chat_id, asset):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM digests WHERE chat_id = ? AND asset = ?", (chat_id, asset)
        )


def get_digests(chat_id=None):
    query = "SELECT chat_id, asset, interval_hours, last_sent_at FROM digests"
    with sqlite3.connect(DB_PATH) as conn:
        if chat_id is None:
            return conn.execute(query).fetchall()
        return conn.execute(query + " WHERE chat_id = ?", (chat_id,)).fetchall()


def mark_digest_sent(chat_id, asset):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE digests SET last_sent_at = ? WHERE chat_id = ? AND asset = ?",
            (datetime.now().isoformat(), chat_id, asset),
        )