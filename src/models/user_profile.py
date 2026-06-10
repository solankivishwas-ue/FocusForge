"""FocusForge — User-profile dataclass with XP / Level maths."""

from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass
from typing import Any


@dataclass
class UserProfile:
    total_xp: int = 0
    current_level: int = 1
    current_streak_days: int = 0
    longest_streak_days: int = 0
    last_active_date: str | None = None
    total_squats: int = 0
    total_water_reminders: int = 0
    lifetime_focus_seconds: int = 0
    created_at: str = ""

    # ── Level maths ─────────────────────────────────────────────────────────

    @staticmethod
    def xp_for_level(level: int) -> int:
        """Total XP required to *reach* a given level (cumulative)."""
        if level <= 1:
            return 0
        return int(100 * (level - 1) ** 2)

    @staticmethod
    def level_from_xp(xp: int) -> int:
        """Return the level that corresponds to *xp* total XP."""
        if xp <= 0:
            return 1
        return max(1, int(math.sqrt(xp / 100)) + 1)

    @property
    def xp_for_current_level(self) -> int:
        return self.xp_for_level(self.current_level)

    @property
    def xp_for_next_level(self) -> int:
        return self.xp_for_level(self.current_level + 1)

    @property
    def xp_progress_in_level(self) -> float:
        """0.0 → 1.0 progress through the current level."""
        lo = self.xp_for_current_level
        hi = self.xp_for_next_level
        span = hi - lo
        if span <= 0:
            return 1.0
        return min(1.0, max(0.0, (self.total_xp - lo) / span))

    @property
    def xp_remaining(self) -> int:
        return max(0, self.xp_for_next_level - self.total_xp)

    # ── Serialisation ───────────────────────────────────────────────────────

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict[str, Any]) -> UserProfile:
        data = dict(row) if not isinstance(row, dict) else row
        return cls(
            total_xp=data.get("total_xp", 0),
            current_level=data.get("current_level", 1),
            current_streak_days=data.get("current_streak_days", 0),
            longest_streak_days=data.get("longest_streak_days", 0),
            last_active_date=data.get("last_active_date"),
            total_squats=data.get("total_squats", 0),
            total_water_reminders=data.get("total_water_reminders", 0),
            lifetime_focus_seconds=data.get("lifetime_focus_seconds", 0),
            created_at=data.get("created_at", ""),
        )
