"""SQLite persistence for a local, single-user demonstration."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def connect(db_path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


def init_db(db_path: str | Path) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with connect(db_path) as connection:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS analyses (
            id TEXT PRIMARY KEY,
            job_id TEXT NOT NULL REFERENCES jobs(id),
            output_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS analyses_job_id ON analyses(job_id);
        """)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_job(db_path: str | Path, title: str, description: str) -> dict:
    item = {"id": uuid4().hex[:16], "title": title, "description": description, "created_at": utcnow()}
    with connect(db_path) as connection:
        connection.execute("INSERT INTO jobs VALUES (:id,:title,:description,:created_at)", item)
    return item


def list_jobs(db_path: str | Path) -> list[dict]:
    with connect(db_path) as connection:
        return [dict(row) for row in connection.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 100")]


def get_job(db_path: str | Path, job_id: str) -> dict | None:
    with connect(db_path) as connection:
        row = connection.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    return dict(row) if row else None


def save_analysis(db_path: str | Path, job_id: str, output: dict) -> None:
    with connect(db_path) as connection:
        connection.execute(
            "INSERT INTO analyses VALUES (?,?,?,?)",
            (uuid4().hex[:16], job_id, json.dumps(output), utcnow()),
        )


def list_analyses(db_path: str | Path, job_id: str) -> list[dict]:
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT output_json,created_at FROM analyses WHERE job_id=? ORDER BY created_at DESC LIMIT 20", (job_id,)
        ).fetchall()
    return [{"created_at": row["created_at"], **json.loads(row["output_json"])} for row in rows]
