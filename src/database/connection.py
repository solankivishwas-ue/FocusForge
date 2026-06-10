"""FocusForge — Thread-safe SQLite connection manager."""

from __future__ import annotations

import logging
import sqlite3
import threading
from pathlib import Path
from typing import Any

from src.database.schema import initialize_schema

logger = logging.getLogger("focusforge.db")


class DatabaseManager:
    """One *logical* connection per thread, WAL mode, auto-schema-init."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._local = threading.local()
        self._lock = threading.Lock()
        self._initialised = False

    # ── connection helpers ───────────────────────────────────────────────

    def _get_raw(self) -> sqlite3.Connection:
        conn: sqlite3.Connection | None = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            self._local.conn = conn
        return conn

    def get_connection(self) -> sqlite3.Connection:
        conn = self._get_raw()
        if not self._initialised:
            with self._lock:
                if not self._initialised:
                    initialize_schema(conn)
                    self._initialised = True
        return conn

    # ── convenience methods ──────────────────────────────────────────────

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        conn = self.get_connection()
        cur = conn.execute(sql, params)
        conn.commit()
        return cur

    def executemany(self, sql: str, seq: list[tuple[Any, ...]]) -> None:
        conn = self.get_connection()
        conn.executemany(sql, seq)
        conn.commit()

    def fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        return self.get_connection().execute(sql, params).fetchone()

    def fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        return self.get_connection().execute(sql, params).fetchall()

    def fetch_value(self, sql: str, params: tuple[Any, ...] = (), default: Any = None) -> Any:
        row = self.fetch_one(sql, params)
        if row is None:
            return default
        return row[0]

    # ── lifecycle ────────────────────────────────────────────────────────

    def close(self) -> None:
        conn: sqlite3.Connection | None = getattr(self._local, "conn", None)
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
            self._local.conn = None
        logger.debug("Database connection closed.")
