from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd


@dataclass
class AuditEvent:
    session_id: str
    role: str
    action: str
    status: str
    masked_actor: str | None = None
    context: dict | None = None


def _ensure_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    # Create table if it does not exist
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            session_id TEXT,
            role TEXT,
            action TEXT,
            status TEXT,
            masked_actor TEXT,
            context TEXT
        )
        """
    )

    # Check existing columns
    cur.execute("PRAGMA table_info(audit_log)")
    columns = [row[1] for row in cur.fetchall()]

    # Add timestamp column if old table does not have it
    if "timestamp" not in columns:
        cur.execute("ALTER TABLE audit_log ADD COLUMN timestamp TEXT")

    conn.commit()


def log_event(db_path, event: AuditEvent) -> None:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    _ensure_schema(conn)

    conn.execute(
        """
        INSERT INTO audit_log (timestamp, session_id, role, action, status, masked_actor, context)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now().isoformat(timespec="seconds"),
            event.session_id,
            event.role,
            event.action,
            event.status,
            event.masked_actor,
            json.dumps(event.context or {}, ensure_ascii=True),
        ),
    )

    conn.commit()
    conn.close()


def read_audit_logs(db_path, actions=None, limit=1000):
    db_path = Path(db_path)

    if not db_path.exists():
        return pd.DataFrame(
            columns=["timestamp", "session_id", "role", "action", "status", "masked_actor", "context"]
        )

    conn = sqlite3.connect(db_path)
    _ensure_schema(conn)

    query = """
        SELECT timestamp, session_id, role, action, status, masked_actor, context
        FROM audit_log
    """

    params = []

    if actions:
        placeholders = ", ".join("?" for _ in actions)
        query += f" WHERE action IN ({placeholders})"
        params.extend(actions)

    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(int(limit))

    df = pd.read_sql_query(query, conn, params=params)

    conn.close()
    return df