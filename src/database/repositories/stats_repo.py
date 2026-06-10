"""FocusForge — Statistics & user-profile repository."""

from __future__ import annotations

from datetime import date, timedelta

from src.database.repositories.base_repo import BaseRepository
from src.models.user_profile import UserProfile
from src.utils.helpers import today_str, now_str


class StatsRepository(BaseRepository):
    """Read/write daily_stats, user_profile, and app_state."""

    # ── Daily stats ──────────────────────────────────────────────────────

    def get_or_create_daily_stats(self, date_str: str) -> dict:
        row = self._fetch_one("SELECT * FROM daily_stats WHERE date=?", (date_str,))
        if row:
            return dict(row)
        self._execute(
            "INSERT INTO daily_stats (date) VALUES (?)", (date_str,)
        )
        row = self._fetch_one("SELECT * FROM daily_stats WHERE date=?", (date_str,))
        return dict(row)  # type: ignore[arg-type]

    def increment_daily_field(self, date_str: str, field: str, amount: int = 1) -> None:
        self.get_or_create_daily_stats(date_str)
        self._execute(
            f"UPDATE daily_stats SET {field} = {field} + ? WHERE date=?",
            (amount, date_str),
        )

    def update_daily_score(self, date_str: str, score: int) -> None:
        self.get_or_create_daily_stats(date_str)
        self._execute(
            "UPDATE daily_stats SET focus_score=? WHERE date=?", (score, date_str)
        )

    def get_daily_stats_range(self, start: str, end: str) -> list[dict]:
        rows = self._fetch_all(
            "SELECT * FROM daily_stats WHERE date BETWEEN ? AND ? ORDER BY date",
            (start, end),
        )
        return [dict(r) for r in rows]

    # ── User profile ─────────────────────────────────────────────────────

    def get_user_profile(self) -> UserProfile:
        row = self._fetch_one("SELECT * FROM user_profile WHERE id=1")
        if row:
            return UserProfile.from_row(row)
        return UserProfile()

    def update_user_profile(self, **kwargs: object) -> None:
        if not kwargs:
            return
        sets = ", ".join(f"{k}=?" for k in kwargs)
        vals = list(kwargs.values())
        self._execute(f"UPDATE user_profile SET {sets} WHERE id=1", tuple(vals))

    def add_xp(self, amount: int) -> None:
        self._execute(
            "UPDATE user_profile SET total_xp = total_xp + ? WHERE id=1", (amount,)
        )
        profile = self.get_user_profile()
        new_level = UserProfile.level_from_xp(profile.total_xp)
        if new_level != profile.current_level:
            self._execute(
                "UPDATE user_profile SET current_level=? WHERE id=1", (new_level,)
            )

    def add_lifetime_focus(self, seconds: int) -> None:
        self._execute(
            "UPDATE user_profile SET lifetime_focus_seconds = lifetime_focus_seconds + ? WHERE id=1",
            (seconds,),
        )

    def add_squats(self, count: int) -> None:
        self._execute(
            "UPDATE user_profile SET total_squats = total_squats + ? WHERE id=1",
            (count,),
        )

    def add_water(self, count: int = 1) -> None:
        self._execute(
            "UPDATE user_profile SET total_water_reminders = total_water_reminders + ? WHERE id=1",
            (count,),
        )

    def update_streak(self, today: str | None = None) -> None:
        today = today or today_str()
        profile = self.get_user_profile()
        yesterday = (date.fromisoformat(today) - timedelta(days=1)).isoformat()

        if profile.last_active_date == today:
            return  # already updated today

        if profile.last_active_date == yesterday:
            new_streak = profile.current_streak_days + 1
        else:
            new_streak = 1

        longest = max(profile.longest_streak_days, new_streak)
        self.update_user_profile(
            current_streak_days=new_streak,
            longest_streak_days=longest,
            last_active_date=today,
        )

    # ── Aggregates ───────────────────────────────────────────────────────

    def get_weekly_focus_seconds(self) -> int:
        d = date.today()
        monday = (d - timedelta(days=d.weekday())).isoformat()
        return self._fetch_value(
            "SELECT COALESCE(SUM(focus_seconds),0) FROM daily_stats WHERE date BETWEEN ? AND ?",
            (monday, today_str()),
            default=0,
        )

    def get_monthly_focus_seconds(self) -> int:
        first = date.today().replace(day=1).isoformat()
        return self._fetch_value(
            "SELECT COALESCE(SUM(focus_seconds),0) FROM daily_stats WHERE date BETWEEN ? AND ?",
            (first, today_str()),
            default=0,
        )

    def get_lifetime_stats(self) -> dict:
        profile = self.get_user_profile()
        total_sessions = self._fetch_value(
            "SELECT COUNT(*) FROM sessions WHERE completed=1", default=0
        )
        total_breaks = self._fetch_value(
            "SELECT COUNT(*) FROM breaks WHERE completed=1", default=0
        )
        return {
            "lifetime_focus_seconds": profile.lifetime_focus_seconds,
            "total_sessions": total_sessions,
            "total_breaks": total_breaks,
            "total_squats": profile.total_squats,
            "total_water": profile.total_water_reminders,
            "longest_streak": profile.longest_streak_days,
            "current_streak": profile.current_streak_days,
        }

    # ── App state (crash recovery) ───────────────────────────────────────

    def save_app_state(self, key: str, value: str) -> None:
        self._execute(
            "INSERT OR REPLACE INTO app_state (key, value) VALUES (?, ?)",
            (key, value),
        )

    def get_app_state(self, key: str) -> str | None:
        return self._fetch_value(
            "SELECT value FROM app_state WHERE key=?", (key,)
        )

    def clear_app_state(self) -> None:
        self._execute("DELETE FROM app_state")
