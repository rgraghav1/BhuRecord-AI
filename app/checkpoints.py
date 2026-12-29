"""Persistent human-in-the-loop checkpoints for portal verification steps.

A worker can create a checkpoint when the official portal requests CAPTCHA or
another human-only verification. An authorised operator completes it in the
browser and calls the resume endpoint. This module never solves or bypasses
CAPTCHA and does not interact with the portal UI.
"""
from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


def _db_path() -> Path:
    path = Path(os.getenv("DATABASE_PATH", "./data/bhurecord.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(_db_path())
    connection.row_factory = sqlite3.Row
    return connection


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def initialise_checkpoints() -> None:
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS human_checkpoints (
                id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('waiting_for_human', 'resumed', 'cancelled')),
                created_at TEXT NOT NULL,
                resumed_at TEXT
            )
            """
        )


def create_checkpoint(task_id: str, reason: str) -> dict:
    initialise_checkpoints()
    checkpoint_id = str(uuid.uuid4())
    created_at = _now()
    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO human_checkpoints (id, task_id, reason, status, created_at)
            VALUES (?, ?, ?, 'waiting_for_human', ?)
            """,
            (checkpoint_id, task_id, reason, created_at),
        )
    return {
        "id": checkpoint_id,
        "task_id": task_id,
        "reason": reason,
        "status": "waiting_for_human",
        "created_at": created_at,
        "resumed_at": None,
    }


def list_checkpoints(status: str | None = None) -> list[dict]:
    initialise_checkpoints()
    query = "SELECT * FROM human_checkpoints"
    params: tuple = ()
    if status:
        query += " WHERE status = ?"
        params = (status,)
    query += " ORDER BY created_at DESC"
    with _connect() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def resume_checkpoint(checkpoint_id: str) -> dict | None:
    initialise_checkpoints()
    resumed_at = _now()
    with _connect() as connection:
        cursor = connection.execute(
            """
            UPDATE human_checkpoints
            SET status = 'resumed', resumed_at = ?
            WHERE id = ? AND status = 'waiting_for_human'
            """,
            (resumed_at, checkpoint_id),
        )
        if cursor.rowcount != 1:
            return None
        row = connection.execute(
            "SELECT * FROM human_checkpoints WHERE id = ?",
            (checkpoint_id,),
        ).fetchone()
    return dict(row)
