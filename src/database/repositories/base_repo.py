"""FocusForge — Abstract base repository."""

from __future__ import annotations

import sqlite3
from typing import Any

from src.database.connection import DatabaseManager


class BaseRepository:
    """Thin convenience wrapper around DatabaseManager for repositories."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def _execute(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        return self._db.execute(sql, params)

    def _fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        return self._db.fetch_one(sql, params)

    def _fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        return self._db.fetch_all(sql, params)

    def _fetch_value(self, sql: str, params: tuple[Any, ...] = (), default: Any = None) -> Any:
        return self._db.fetch_value(sql, params, default)
