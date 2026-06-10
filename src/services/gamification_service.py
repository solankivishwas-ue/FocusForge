"""FocusForge — Gamification service (XP, levels, achievements)."""

from __future__ import annotations

import logging
from datetime import datetime

from src.models.achievement import Achievement
from src.models.user_profile import UserProfile
from src.utils.constants import (
    XP_FOCUS_SESSION, XP_BREAK_COMPLETE, XP_STREAK_BONUS,
    XP_DAILY_GOAL, XP_WEEKLY_GOAL,
)
from src.utils.helpers import now_str, today_str

logger = logging.getLogger("focusforge.gamification")


class GamificationService:
    """Awards XP, computes levels, checks and unlocks achievements."""

    def __init__(self, stats_repo, achievement_repo, session_repo) -> None:
        self._stats = stats_repo
        self._ach = achievement_repo
        self._sess = session_repo

    # ── XP awards ────────────────────────────────────────────────────────

    def award_focus_session_xp(self) -> tuple[int, list[Achievement]]:
        xp = XP_FOCUS_SESSION
        self._stats.add_xp(xp)
        self._stats.increment_daily_field(today_str(), "xp_earned", xp)
        unlocked = self.check_all_achievements()
        logger.info("+%d XP (focus session)", xp)
        return xp, unlocked

    def award_break_complete_xp(self, squats: int = 0) -> tuple[int, list[Achievement]]:
        xp = XP_BREAK_COMPLETE
        self._stats.add_xp(xp)
        self._stats.increment_daily_field(today_str(), "xp_earned", xp)
        if squats > 0:
            self._stats.add_squats(squats)
            self._stats.increment_daily_field(today_str(), "squats_done", squats)
        unlocked = self.check_all_achievements()
        logger.info("+%d XP (break complete, %d squats)", xp, squats)
        return xp, unlocked

    def award_streak_bonus(self) -> tuple[int, list[Achievement]]:
        xp = XP_STREAK_BONUS
        self._stats.add_xp(xp)
        self._stats.increment_daily_field(today_str(), "xp_earned", xp)
        unlocked = self.check_all_achievements()
        logger.info("+%d XP (streak bonus)", xp)
        return xp, unlocked

    def award_daily_goal(self) -> tuple[int, list[Achievement]]:
        xp = XP_DAILY_GOAL
        self._stats.add_xp(xp)
        self._stats.increment_daily_field(today_str(), "xp_earned", xp)
        unlocked = self.check_all_achievements()
        logger.info("+%d XP (daily goal)", xp)
        return xp, unlocked

    def award_weekly_goal(self) -> tuple[int, list[Achievement]]:
        xp = XP_WEEKLY_GOAL
        self._stats.add_xp(xp)
        self._stats.increment_daily_field(today_str(), "xp_earned", xp)
        unlocked = self.check_all_achievements()
        logger.info("+%d XP (weekly goal)", xp)
        return xp, unlocked

    # ── Achievement checks ───────────────────────────────────────────────

    def check_all_achievements(self) -> list[Achievement]:
        """Check every achievement condition; returns newly unlocked list."""
        newly: list[Achievement] = []
        profile = self._stats.get_user_profile()
        sessions_today = self._sess.count_completed_today()
        total_sessions = self._sess.count_total_completed()
        categories_used = len(self._sess.get_distinct_categories_used())
        full_breaks = self._sess.count_full_checklist_breaks()

        checks: dict[str, int] = {
            "first_focus":    min(total_sessions, 1),
            "triple_threat":  sessions_today,
            "marathon_coder": sessions_today,
            "week_warrior":   profile.current_streak_days,
            "two_week_blaze": profile.current_streak_days,
            "month_master":   profile.current_streak_days,
            "century":        total_sessions,
            "500_club":       total_sessions,
            "squat_starter":  profile.total_squats,
            "squat_master":   profile.total_squats,
            "hydrated":       profile.total_water_reminders,
            "deep_work_10":   profile.lifetime_focus_seconds,
            "deep_work_50":   profile.lifetime_focus_seconds,
            "deep_work_100":  profile.lifetime_focus_seconds,
            "deep_work_500":  profile.lifetime_focus_seconds,
            "all_rounder":    categories_used,
            "level_5":        profile.current_level,
            "level_10":       profile.current_level,
            "level_20":       profile.current_level,
            "break_master":   full_breaks,
        }

        # Time-based achievements
        hour = datetime.now().hour
        if hour < 7 and sessions_today > 0:
            checks["early_bird"] = 1
        if hour >= 22 and sessions_today > 0:
            checks["night_owl"] = 1

        now = now_str()
        for ach_id, progress in checks.items():
            if self._ach.is_unlocked(ach_id):
                continue
            ach = self._ach.get_achievement(ach_id)
            if ach is None:
                continue
            self._ach.update_progress(ach_id, progress)
            if progress >= ach.target:
                self._ach.unlock(ach_id, now)
                self._stats.add_xp(ach.xp_reward)
                ach.unlocked = True
                ach.unlocked_at = now
                ach.progress = progress
                newly.append(ach)
                logger.info("Achievement unlocked: %s (+%d XP)", ach.name, ach.xp_reward)

        return newly

    # ── Queries ──────────────────────────────────────────────────────────

    def get_profile(self) -> UserProfile:
        return self._stats.get_user_profile()

    def get_all_achievements(self) -> list[Achievement]:
        return self._ach.get_all()
