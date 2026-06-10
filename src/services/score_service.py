"""FocusForge — Daily Focus Score calculator."""

from __future__ import annotations

import logging

from src.utils.helpers import today_str
from src.utils.constants import SCORE_LABELS

logger = logging.getLogger("focusforge.score")


class ScoreService:
    """Calculate a 0–100 daily Focus Score from multiple dimensions."""

    def __init__(self, session_repo, stats_repo, settings_repo) -> None:
        self._sess = session_repo
        self._stats = stats_repo
        self._settings = settings_repo

    def calculate_daily_score(self, date_str: str | None = None) -> tuple[int, str, str]:
        """Return (score, label, colour_hex)."""
        date_str = date_str or today_str()
        breakdown = self.get_score_breakdown(date_str)
        score = int(min(100, sum(breakdown.values())))
        label, colour = self.get_label_for_score(score)
        # Persist
        self._stats.update_daily_score(date_str, score)
        return score, label, colour

    def get_score_breakdown(self, date_str: str | None = None) -> dict[str, float]:
        date_str = date_str or today_str()
        goals = self._settings.get_goal_settings()

        sessions_today = self._sess.count_completed_today()
        breaks_today = self._sess.count_completed_breaks_today()
        focus_secs = self._sess.get_total_focus_seconds_today()
        profile = self._stats.get_user_profile()

        daily_session_goal = int(goals.get("daily_sessions", 5))
        daily_hour_goal = float(goals.get("daily_focus_hours", 8))

        # 1. Sessions completed (40 pts)
        session_score = min(40.0, (sessions_today / max(1, daily_session_goal)) * 40)

        # 2. Break compliance (20 pts)
        if sessions_today > 0:
            break_ratio = breaks_today / sessions_today
            break_score = min(20.0, break_ratio * 20)
        else:
            break_score = 0.0

        # 3. Consistency / streak (20 pts)
        streak = profile.current_streak_days
        consistency_score = min(20.0, (streak / 7) * 20)

        # 4. Goal progress (20 pts)
        focus_hours = focus_secs / 3600
        goal_score = min(20.0, (focus_hours / max(0.1, daily_hour_goal)) * 20)

        return {
            "sessions": round(session_score, 1),
            "breaks": round(break_score, 1),
            "consistency": round(consistency_score, 1),
            "goal_progress": round(goal_score, 1),
        }

    @staticmethod
    def get_label_for_score(score: int) -> tuple[str, str]:
        for (lo, hi), (label, colour) in SCORE_LABELS.items():
            if lo <= score < hi:
                return label, colour
        return "Needs Improvement", "#ef4444"
