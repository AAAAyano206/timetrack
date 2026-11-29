"""SQLite 里存时间片段。"""

from __future__ import annotations

import datetime as dt
import os
import sqlite3
from pathlib import Path
from typing import List, Optional


def default_home() -> Path:
    return Path(os.environ.get("TIMETRACK_HOME") or (Path.home() / ".timetrack"))


def connect(path: Optional[Path] = None) -> sqlite3.Connection:
    path = Path(path) if path else default_home() / "events.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS spans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_ts INTEGER NOT NULL,
            end_ts INTEGER NOT NULL,
            app TEXT NOT NULL,
            title TEXT NOT NULL DEFAULT '',
            project TEXT NOT NULL DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS spans_start ON spans(start_ts);
        CREATE INDEX IF NOT EXISTS spans_project ON spans(project);
        """
    )
    return conn


def add_span(conn: sqlite3.Connection, start_ts: int, end_ts: int, app: str, title: str = "", project: str = "") -> int:
    if end_ts <= start_ts:
        return 0
    cur = conn.execute(
        "INSERT INTO spans (start_ts, end_ts, app, title, project) VALUES (?, ?, ?, ?, ?)",
        (int(start_ts), int(end_ts), app, title or "", project or ""),
    )
    conn.commit()
    return int(cur.lastrowid)


def day_bounds(day: str) -> tuple:
    """'today' / 'YYYY-MM-DD' → 当天 00:00 的 epoch（本地时区）。"""

    if day in ("today", ""):
        date = dt.date.today()
    elif day == "yesterday":
        date = dt.date.today() - dt.timedelta(days=1)
    else:
        date = dt.date.fromisoformat(day)
    start = dt.datetime.combine(date, dt.time.min)
    end = start + dt.timedelta(days=1)
    return int(start.timestamp()), int(end.timestamp())


def spans(conn: sqlite3.Connection, start_ts: int, end_ts: int) -> List[sqlite3.Row]:
    return list(
        conn.execute(
            "SELECT * FROM spans WHERE end_ts > ? AND start_ts < ? ORDER BY start_ts",
            (start_ts, end_ts),
        )
    )


def totals(conn: sqlite3.Connection, start_ts: int, end_ts: int, by: str = "project") -> List[tuple]:
    column = "app" if by == "app" else "project"
    rows = conn.execute(
        "SELECT %s AS key, SUM(end_ts - start_ts) AS seconds, COUNT(*) AS spans "
        "FROM spans WHERE end_ts > ? AND start_ts < ? GROUP BY %s ORDER BY seconds DESC" % (column, column),
        (start_ts, end_ts),
    )
    return [(row["key"], int(row["seconds"]), int(row["spans"])) for row in rows]


def last_days(conn: sqlite3.Connection, limit: int = 14) -> List[str]:
    rows = conn.execute("SELECT DISTINCT date(start_ts, 'unixepoch', 'localtime') AS day FROM spans ORDER BY day DESC LIMIT ?", (limit,))
    return [row["day"] for row in rows]
