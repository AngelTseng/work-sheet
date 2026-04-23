from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

DB_PATH = Path(__file__).with_name("work_hub.db")

STATUS_OPTIONS = ("Not Started", "In Progress", "Done")
PRIORITY_OPTIONS = ("Low", "Medium", "High")
ASSIGNMENT_TYPE_OPTIONS = ("Manager Assigned", "Peer Collaboration", "Self-created")

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            '''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                source TEXT NOT NULL DEFAULT 'Manual',
                source_ref TEXT,
                created_by TEXT NOT NULL,
                assigned_by TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                assignment_type TEXT NOT NULL DEFAULT 'Self-created',
                status TEXT NOT NULL DEFAULT 'Not Started',
                priority TEXT NOT NULL DEFAULT 'Medium',
                due_date TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                started_at TEXT,
                completed_at TEXT,
                tags TEXT
            )
            '''
        )
        conn.commit()

def reset_db() -> None:
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS tasks")
        conn.commit()
    init_db()

def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat(sep=" ")

def _validate(status: str, priority: str, assignment_type: str) -> None:
    if status not in STATUS_OPTIONS:
        raise ValueError(f"Invalid status: {status}")
    if priority not in PRIORITY_OPTIONS:
        raise ValueError(f"Invalid priority: {priority}")
    if assignment_type not in ASSIGNMENT_TYPE_OPTIONS:
        raise ValueError(f"Invalid assignment_type: {assignment_type}")

def create_task(
    title: str,
    description: str,
    created_by: str,
    assigned_by: str,
    owner_name: str,
    assignment_type: str = "Self-created",
    status: str = "Not Started",
    priority: str = "Medium",
    due_date: str | None = None,
    source: str = "Manual",
    source_ref: str | None = None,
    tags: str | None = None,
) -> int:
    _validate(status, priority, assignment_type)

    ts = now_iso()
    started_at = ts if status == "In Progress" else None
    completed_at = ts if status == "Done" else None

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            '''
            INSERT INTO tasks
            (title, description, source, source_ref, created_by, assigned_by, owner_name,
             assignment_type, status, priority, due_date, created_at, updated_at,
             started_at, completed_at, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                title,
                description,
                source,
                source_ref,
                created_by,
                assigned_by,
                owner_name,
                assignment_type,
                status,
                priority,
                due_date,
                ts,
                ts,
                started_at,
                completed_at,
                tags,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)

def list_tasks() -> list[sqlite3.Row]:
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            '''
            SELECT *
            FROM tasks
            ORDER BY
                CASE status
                    WHEN 'In Progress' THEN 1
                    WHEN 'Not Started' THEN 2
                    WHEN 'Done' THEN 3
                    ELSE 4
                END,
                COALESCE(due_date, '9999-12-31') ASC,
                updated_at DESC
            '''
        )
        return list(cur.fetchall())

def get_task(task_id: int) -> sqlite3.Row | None:
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return cur.fetchone()

def update_task(
    task_id: int,
    *,
    title: str,
    description: str,
    created_by: str,
    assigned_by: str,
    owner_name: str,
    assignment_type: str,
    status: str,
    priority: str,
    due_date: str | None,
    tags: str | None,
) -> None:
    _validate(status, priority, assignment_type)
    existing = get_task(task_id)
    if existing is None:
        raise ValueError(f"Task not found: {task_id}")

    ts = now_iso()
    started_at = existing["started_at"]
    completed_at = existing["completed_at"]

    if status == "In Progress" and not started_at:
        started_at = ts
    if status == "Done" and not completed_at:
        completed_at = ts
    if status != "Done":
        completed_at = None

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            '''
            UPDATE tasks
            SET title = ?, description = ?, created_by = ?, assigned_by = ?, owner_name = ?,
                assignment_type = ?, status = ?, priority = ?, due_date = ?, updated_at = ?,
                started_at = ?, completed_at = ?, tags = ?
            WHERE id = ?
            ''',
            (
                title,
                description,
                created_by,
                assigned_by,
                owner_name,
                assignment_type,
                status,
                priority,
                due_date,
                ts,
                started_at,
                completed_at,
                tags,
                task_id,
            ),
        )
        conn.commit()

def quick_update_status(task_id: int, status: str) -> None:
    existing = get_task(task_id)
    if existing is None:
        raise ValueError(f"Task not found: {task_id}")
    update_task(
        task_id,
        title=existing["title"],
        description=existing["description"] or "",
        created_by=existing["created_by"],
        assigned_by=existing["assigned_by"],
        owner_name=existing["owner_name"],
        assignment_type=existing["assignment_type"],
        status=status,
        priority=existing["priority"],
        due_date=existing["due_date"],
        tags=existing["tags"],
    )

def delete_task(task_id: int) -> None:
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()

def task_rows_to_dicts(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(r) for r in rows]