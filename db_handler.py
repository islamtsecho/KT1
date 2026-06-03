import sqlite3
from datetime import date

from config import DB_PATH, SCHEMA_PATH


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with _get_conn() as conn:
        conn.executescript(sql)


def save_entry(
    user_id: int,
    mood: int,
    work_hours: float,
    sleep_hours: float,
    comment: str = "",
) -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO entries
                (user_id, entry_date, mood, work_hours, sleep_hours, comment)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, date.today().isoformat(),
             mood, work_hours, sleep_hours, comment),
        )


def get_entries(user_id: int, days: int) -> list:
    with _get_conn() as conn:
        rows = conn.execute(
            """
            SELECT entry_date, mood, work_hours, sleep_hours, comment
            FROM   entries
            WHERE  user_id = ?
            ORDER  BY entry_date DESC
            LIMIT  ?
            """,
            (user_id, days),
        ).fetchall()
    return [tuple(r) for r in rows]


def clear_entries(user_id: int) -> None:
    with _get_conn() as conn:
        conn.execute("DELETE FROM entries WHERE user_id = ?", (user_id,))


def get_reminder(user_id: int):
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT reminder_time FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    return row[0] if row else None


def set_reminder(user_id: int, time_str: str) -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, reminder_time)
            VALUES (?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET reminder_time = excluded.reminder_time
            """,
            (user_id, time_str),
        )
