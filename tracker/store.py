import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS departures (
    stop_id TEXT PRIMARY KEY,
    eva TEXT NOT NULL,
    line TEXT NOT NULL,
    destination TEXT NOT NULL,
    planned TEXT NOT NULL,
    changed TEXT,
    platform TEXT NOT NULL,
    cancelled INTEGER NOT NULL DEFAULT 0,
    checked_at TEXT
)
"""


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(SCHEMA)

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def save(self, eva, departures, now):
        rows = [
            (
                d.stop_id,
                eva,
                d.line,
                d.destination,
                d.planned.isoformat(),
                d.changed.isoformat() if d.changed else None,
                d.platform,
                int(d.cancelled),
                now.isoformat(),
            )
            for d in departures
        ]
        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO departures
                    (stop_id, eva, line, destination, planned, changed, platform, cancelled, checked_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (stop_id) DO UPDATE SET
                    line = excluded.line,
                    destination = excluded.destination,
                    planned = excluded.planned,
                    changed = COALESCE(excluded.changed, changed),
                    platform = excluded.platform,
                    cancelled = excluded.cancelled,
                    checked_at = excluded.checked_at
                """,
                rows,
            )

    def last_checked(self, eva):
        with self._connect() as connection:
            value = connection.execute(
                "SELECT MAX(checked_at) FROM departures WHERE eva = ?", (eva,)
            ).fetchone()[0]
        return datetime.fromisoformat(value) if value else None

    def departures(self, eva):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM departures WHERE eva = ? ORDER BY planned", (eva,)
            ).fetchall()
        return [
            {
                "stop_id": row["stop_id"],
                "line": row["line"],
                "destination": row["destination"],
                "planned": datetime.fromisoformat(row["planned"]),
                "changed": datetime.fromisoformat(row["changed"]) if row["changed"] else None,
                "platform": row["platform"],
                "cancelled": bool(row["cancelled"]),
                "checked_at": datetime.fromisoformat(row["checked_at"]) if row["checked_at"] else None,
            }
            for row in rows
        ]
