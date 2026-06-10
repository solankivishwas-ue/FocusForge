"""FocusForge — Settings repository (key-value store)."""

from __future__ import annotations

from typing import Any

from src.database.repositories.base_repo import BaseRepository
from src.utils.helpers import now_str


class SettingsRepository(BaseRepository):
    """Key-value settings backed by the *settings* table."""

    def get(self, key: str, default: str = "") -> str:
        val = self._fetch_value("SELECT value FROM settings WHERE key=?", (key,))
        return val if val is not None else default

    def get_int(self, key: str, default: int = 0) -> int:
        try:
            return int(self.get(key, str(default)))
        except (ValueError, TypeError):
            return default

    def get_bool(self, key: str, default: bool = False) -> bool:
        val = self.get(key, "1" if default else "0")
        return val in ("1", "true", "True", "yes")

    def get_float(self, key: str, default: float = 0.0) -> float:
        try:
            return float(self.get(key, str(default)))
        except (ValueError, TypeError):
            return default

    def set(self, key: str, value: Any) -> None:
        self._execute(
            "INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?, ?, ?)",
            (key, str(value), now_str()),
        )

    def get_all(self) -> dict[str, str]:
        rows = self._fetch_all("SELECT key, value FROM settings")
        return {r["key"]: r["value"] for r in rows}

    # ── Convenience bundles ──────────────────────────────────────────────

    def get_timer_settings(self) -> dict[str, int]:
        return {
            "focus_minutes": self.get_int("focus_minutes", 90),
            "break_minutes": self.get_int("break_minutes", 10),
            "long_break_minutes": self.get_int("long_break_minutes", 30),
            "sessions_before_long_break": self.get_int("sessions_before_long_break", 3),
        }

    def get_goal_settings(self) -> dict[str, float]:
        return {
            "daily_focus_hours": self.get_float("daily_focus_hours", 8.0),
            "weekly_focus_hours": self.get_float("weekly_focus_hours", 40.0),
            "daily_sessions": self.get_int("daily_sessions", 5),
        }

    def save_timer_settings(self, focus: int, brk: int, long_brk: int, sessions: int) -> None:
        self.set("focus_minutes", focus)
        self.set("break_minutes", brk)
        self.set("long_break_minutes", long_brk)
        self.set("sessions_before_long_break", sessions)

    def save_goal_settings(self, daily_hours: float, weekly_hours: float, daily_sessions: int) -> None:
        self.set("daily_focus_hours", daily_hours)
        self.set("weekly_focus_hours", weekly_hours)
        self.set("daily_sessions", daily_sessions)
