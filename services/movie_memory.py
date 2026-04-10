import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data/movies.db")


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS seen_movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                first_seen_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL,
                UNIQUE(title)
            )
        """)
        conn.commit()


def get_seen_titles() -> set[str]:
    init_db()
    with get_conn() as conn:
        rows = conn.execute("SELECT title FROM seen_movies").fetchall()
    return {row["title"] for row in rows}


def upsert_seen_movies(titles: list[str]):
    init_db()
    now = datetime.utcnow().isoformat()
    with get_conn() as conn:
        for title in titles:
            conn.execute("""
                INSERT INTO seen_movies (title, first_seen_at, last_seen_at)
                VALUES (?, ?, ?)
                ON CONFLICT(title) DO UPDATE SET last_seen_at=excluded.last_seen_at
            """, (title, now, now))
        conn.commit()


def get_new_titles(current_titles: list[str]) -> list[str]:
    seen = get_seen_titles()
    return [title for title in current_titles if title not in seen]