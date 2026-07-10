import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import DB_PATH


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db(db_path: Path = DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS targets (
                id INTEGER PRIMARY KEY,
                url TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP NOT NULL
            );

            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY,
                target_id INTEGER NOT NULL,
                status_code INTEGER NOT NULL,
                latency_ms INTEGER NOT NULL,
                is_up BOOLEAN NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                FOREIGN KEY (target_id) REFERENCES targets(id)
            );

            CREATE INDEX IF NOT EXISTS idx_metrics_target_timestamp
                ON metrics(target_id, timestamp DESC);
            """
        )
        conn.commit()


@contextmanager
def get_connection(db_path: Path = DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def insert_target(url: str, db_path: Path = DB_PATH) -> dict[str, Any]:
    created_at = _utc_now()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO targets (url, created_at) VALUES (?, ?)",
            (url, created_at),
        )
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "url": url,
            "created_at": created_at,
        }


def list_target_urls(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT id, url FROM targets ORDER BY id").fetchall()
        return [dict(row) for row in rows]


def insert_metric(
    target_id: int,
    status_code: int,
    latency_ms: int,
    is_up: bool,
    db_path: Path = DB_PATH,
) -> None:
    timestamp = _utc_now()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO metrics (target_id, status_code, latency_ms, is_up, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (target_id, status_code, latency_ms, is_up, timestamp),
        )
        conn.commit()


def list_targets_with_latest_metric(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                t.id,
                t.url,
                t.created_at,
                m.status_code,
                m.latency_ms,
                m.is_up,
                m.timestamp AS metric_timestamp
            FROM targets t
            LEFT JOIN metrics m ON m.id = (
                SELECT id
                FROM metrics
                WHERE target_id = t.id
                ORDER BY timestamp DESC
                LIMIT 1
            )
            ORDER BY t.id
            """
        ).fetchall()

    results: list[dict[str, Any]] = []
    for row in rows:
        target = {
            "id": row["id"],
            "url": row["url"],
            "created_at": row["created_at"],
            "latest_metric": None,
        }
        if row["metric_timestamp"] is not None:
            target["latest_metric"] = {
                "status_code": row["status_code"],
                "latency_ms": row["latency_ms"],
                "is_up": bool(row["is_up"]),
                "timestamp": row["metric_timestamp"],
            }
        results.append(target)
    return results
