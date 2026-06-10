"""FocusForge — Achievement repository."""

from __future__ import annotations

from src.database.repositories.base_repo import BaseRepository
from src.models.achievement import Achievement


class AchievementRepository(BaseRepository):
    """Read/write operations for achievements."""

    def get_all(self) -> list[Achievement]:
        rows = self._fetch_all("SELECT * FROM achievements ORDER BY unlocked DESC, name")
        return [Achievement.from_row(r) for r in rows]

    def get_unlocked(self) -> list[Achievement]:
        rows = self._fetch_all(
            "SELECT * FROM achievements WHERE unlocked=1 ORDER BY unlocked_at DESC"
        )
        return [Achievement.from_row(r) for r in rows]

    def get_locked(self) -> list[Achievement]:
        rows = self._fetch_all(
            "SELECT * FROM achievements WHERE unlocked=0 ORDER BY name"
        )
        return [Achievement.from_row(r) for r in rows]

    def get_achievement(self, achievement_id: str) -> Achievement | None:
        row = self._fetch_one("SELECT * FROM achievements WHERE id=?", (achievement_id,))
        return Achievement.from_row(row) if row else None

    def is_unlocked(self, achievement_id: str) -> bool:
        val = self._fetch_value(
            "SELECT unlocked FROM achievements WHERE id=?", (achievement_id,), default=0
        )
        return bool(val)

    def unlock(self, achievement_id: str, unlocked_at: str) -> None:
        self._execute(
            "UPDATE achievements SET unlocked=1, unlocked_at=? WHERE id=?",
            (unlocked_at, achievement_id),
        )

    def update_progress(self, achievement_id: str, progress: int) -> None:
        self._execute(
            "UPDATE achievements SET progress=? WHERE id=?",
            (progress, achievement_id),
        )
