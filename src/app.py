"""FocusForge — Application orchestrator.

Wires together all repositories, services, and UI screens.
"""

from __future__ import annotations

import logging
from pathlib import Path

from src.database.connection import DatabaseManager
from src.database.repositories.session_repo import SessionRepository
from src.database.repositories.stats_repo import StatsRepository
from src.database.repositories.achievement_repo import AchievementRepository
from src.database.repositories.settings_repo import SettingsRepository

from src.services.timer_service import TimerService
from src.services.gamification_service import GamificationService
from src.services.health_service import HealthService
from src.services.analytics_service import AnalyticsService
from src.services.motivation_service import MotivationService
from src.services.notification_service import NotificationService
from src.services.sound_service import SoundService
from src.services.export_service import ExportService
from src.services.score_service import ScoreService

from src.models.enums import SessionState

from src.ui.main_window import MainWindow
from src.ui.screens.timer_screen import TimerScreen
from src.ui.screens.dashboard_screen import DashboardScreen
from src.ui.screens.analytics_screen import AnalyticsScreen
from src.ui.screens.achievements_screen import AchievementsScreen
from src.ui.screens.settings_screen import SettingsScreen
from src.ui.screens.export_screen import ExportScreen
from src.ui.dialogs.break_dialog import BreakDialog
from src.ui.dialogs.hardcore_dialog import HardcoreDialog

from src.utils.helpers import format_duration_hours

logger = logging.getLogger("focusforge.app")


class App:
    """Central orchestrator — creates repos, services, UI, and manages lifecycle."""

    def __init__(self, db_path: Path) -> None:
        logger.info("Initialising FocusForge...")

        # ── Database ─────────────────────────────────────────────────────
        self.db = DatabaseManager(db_path)
        self.db.get_connection()  # triggers schema init

        # ── Repositories ─────────────────────────────────────────────────
        self.session_repo = SessionRepository(self.db)
        self.stats_repo = StatsRepository(self.db)
        self.achievement_repo = AchievementRepository(self.db)
        self.settings_repo = SettingsRepository(self.db)

        # ── Services ─────────────────────────────────────────────────────
        self.notification_service = NotificationService()
        self.sound_service = SoundService()
        self.health_service = HealthService()

        self.gamification_service = GamificationService(
            self.stats_repo, self.achievement_repo, self.session_repo,
        )
        self.motivation_service = MotivationService(
            self.stats_repo, self.session_repo, self.settings_repo,
        )
        self.analytics_service = AnalyticsService(
            self.session_repo, self.stats_repo,
        )
        self.score_service = ScoreService(
            self.session_repo, self.stats_repo, self.settings_repo,
        )
        self.export_service = ExportService(
            self.session_repo, self.stats_repo,
        )

        self.timer_service = TimerService(
            session_repo=self.session_repo,
            stats_repo=self.stats_repo,
            settings_repo=self.settings_repo,
            on_tick=self._on_tick,
            on_state_change=self._on_state_change,
            on_session_complete=self._on_session_complete,
            on_break_complete=self._on_break_complete,
        )

        # Apply saved notification/sound prefs
        self.notification_service.enabled = self.settings_repo.get_bool(
            "notifications_enabled", True
        )
        self.sound_service.enabled = self.settings_repo.get_bool(
            "sound_enabled", True
        )

        # ── UI ───────────────────────────────────────────────────────────
        self.window = MainWindow(self)
        content = self.window.get_content_parent()

        self._timer_screen = TimerScreen(content, self)
        self._dashboard_screen = DashboardScreen(content, self)
        self._analytics_screen = AnalyticsScreen(content, self)
        self._achievements_screen = AchievementsScreen(content, self)
        self._settings_screen = SettingsScreen(content, self)
        self._export_screen = ExportScreen(content, self)

        self.window.register_screen("timer", self._timer_screen)
        self.window.register_screen("dashboard", self._dashboard_screen)
        self.window.register_screen("analytics", self._analytics_screen)
        self.window.register_screen("achievements", self._achievements_screen)
        self.window.register_screen("settings", self._settings_screen)
        self.window.register_screen("export", self._export_screen)

        # Start on timer screen
        self.window.show_screen("timer")

        # Try crash recovery
        self._try_restore()

        # Update sidebar info
        self._update_sidebar_info()

        logger.info("FocusForge ready.")

    # ── Public API ───────────────────────────────────────────────────────

    def run(self) -> None:
        """Start the Tkinter main loop."""
        self.window.mainloop()

    def start_focus_session(self, category: str) -> None:
        """Begin a new focus session with the given category."""
        self.timer_service.start_focus(category)
        self.notification_service.focus_started(category)
        self.sound_service.play_start()
        logger.info("Focus session started: %s", category)

    # ── Timer callbacks (called from timer thread → must schedule to main thread) ──

    def _on_tick(self, remaining: int, progress: float, state: SessionState) -> None:
        try:
            self.window.after(0, self._timer_screen.on_tick, remaining, progress, state)
        except Exception:
            pass

    def _on_state_change(self, state: SessionState) -> None:
        try:
            self.window.after(0, self._timer_screen.on_state_change, state)
            self.window.after(0, self._update_sidebar_info)
        except Exception:
            pass

    def _on_session_complete(self) -> None:
        """Focus session finished — award XP, check achievements, open break dialog."""
        try:
            # Award XP
            xp, unlocked = self.gamification_service.award_focus_session_xp()

            # Notifications
            sessions_today = self.session_repo.count_completed_today()
            self.notification_service.focus_completed(sessions_today)
            self.sound_service.play_focus_complete()

            # Check achievements
            for ach in unlocked:
                self.notification_service.achievement_unlocked(ach.name)
                self.sound_service.play_achievement()

            # Check level up
            profile = self.gamification_service.get_profile()
            old_level = profile.current_level
            # Level is recalculated from total XP in the profile
            if profile.current_level > old_level:
                self.notification_service.level_up(profile.current_level)
                self.sound_service.play_level_up()

            # Check daily goal
            goals = self.settings_repo.get_goal_settings()
            daily_target = int(goals.get("daily_sessions", 5))
            if sessions_today >= daily_target:
                self.gamification_service.award_daily_goal()
                self.notification_service.daily_goal_achieved()

            # Refresh UI
            self.window.after(0, self._timer_screen.refresh_stats)

            # Open break dialog
            self.window.after(100, self._open_break_dialog)

        except Exception:
            logger.exception("Error in on_session_complete")

    def _on_break_complete(self) -> None:
        """Break timer finished (auto or manual)."""
        try:
            self.notification_service.break_completed()
            self.sound_service.play_break_complete()
            self.window.after(0, self._timer_screen.refresh_stats)
            self.window.after(0, self._update_sidebar_info)
        except Exception:
            logger.exception("Error in on_break_complete")

    # ── Break dialog ─────────────────────────────────────────────────────

    def _open_break_dialog(self) -> None:
        """Open break or hardcore break dialog depending on settings."""
        ts = self.settings_repo.get_timer_settings()
        sb = ts["sessions_before_long_break"]
        session_count = self.timer_service.session_count

        if session_count > 0 and session_count % sb == 0:
            break_type = "long"
            duration = ts["long_break_minutes"]
        else:
            break_type = "short"
            duration = ts["break_minutes"]

        challenge = self.health_service.get_random_challenge(session_count)
        is_hardcore = self.settings_repo.get_bool("hardcore_mode", False)

        if is_hardcore:
            motivation = self.motivation_service.get_break_message()
            HardcoreDialog(
                parent=self.window,
                break_type=break_type,
                duration_minutes=duration,
                challenge=challenge,
                motivation_msg=motivation,
                on_complete=self._on_break_dialog_complete,
            )
        else:
            checklist = self.health_service.get_break_checklist()
            BreakDialog(
                parent=self.window,
                break_type=break_type,
                duration_minutes=duration,
                checklist=checklist,
                challenge=challenge,
                on_complete=self._on_break_dialog_complete,
            )

        # Also start the break timer in the service
        self.timer_service.start_break()
        self.notification_service.break_started(break_type)

    def _on_break_dialog_complete(self, results: dict) -> None:
        """Called when the user completes the break dialog checklist."""
        if not results:
            return

        try:
            squats = results.get("squats_done", 0)
            water = results.get("water_done", 0)

            # Update break record in DB
            if self.timer_service._current_break_id is not None:
                self.session_repo.update_break_checklist(
                    self.timer_service._current_break_id, results,
                )

            # Award break XP
            xp, unlocked = self.gamification_service.award_break_complete_xp(squats * 10)

            # Update water counter
            if water:
                self.stats_repo.add_water()

            # Check for achievements
            for ach in unlocked:
                self.notification_service.achievement_unlocked(ach.name)
                self.sound_service.play_achievement()

            # Refresh stats
            self._timer_screen.refresh_stats()

        except Exception:
            logger.exception("Error processing break results")

    # ── Crash recovery ───────────────────────────────────────────────────

    def _try_restore(self) -> None:
        restored = self.timer_service.restore_state()
        if restored:
            logger.info("Crash recovery: restored timer state.")
            self.notification_service.notify(
                "🔄 Session Restored",
                "FocusForge recovered your previous session.",
            )

    # ── Sidebar info ─────────────────────────────────────────────────────

    def _update_sidebar_info(self) -> None:
        try:
            profile = self.gamification_service.get_profile()
            today_secs = self.session_repo.get_total_focus_seconds_today()
            state = self.timer_service.state
            state_label = {
                SessionState.IDLE: "Ready",
                SessionState.FOCUSING: "🟢 Focusing",
                SessionState.ON_BREAK: "☕ On Break",
                SessionState.ON_LONG_BREAK: "🌿 Long Break",
                SessionState.PAUSED: "⏸ Paused",
            }.get(state, "")

            text = (
                f"{state_label}\n"
                f"Level {profile.current_level}  •  {profile.total_xp} XP\n"
                f"Today: {format_duration_hours(today_secs)}\n"
                f"Streak: {profile.current_streak_days}d 🔥"
            )
            self.window.update_bottom_info(text)
        except Exception:
            pass

    # ── Shutdown ─────────────────────────────────────────────────────────

    def on_shutdown(self) -> None:
        """Clean shutdown — save state, close DB."""
        logger.info("Shutting down FocusForge...")
        try:
            if self.timer_service.state != SessionState.IDLE:
                self.timer_service.save_state()
            self.timer_service.stop()
        except Exception:
            logger.exception("Error saving timer state")

        try:
            self.db.close()
        except Exception:
            pass
        logger.info("FocusForge shut down.")
