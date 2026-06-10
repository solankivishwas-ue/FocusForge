"""FocusForge — Desktop notification service."""

from __future__ import annotations

import logging
import threading

logger = logging.getLogger("focusforge.notifications")


class NotificationService:
    """Desktop toast notifications via plyer (non-blocking)."""

    def __init__(self) -> None:
        self._enabled = True

    @property
    def enabled(self) -> bool:
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:
        self._enabled = value

    def notify(self, title: str, message: str, timeout: int = 10) -> None:
        if not self._enabled:
            return

        def _send():
            try:
                from plyer import notification as plyer_notification
                plyer_notification.notify(
                    title=title,
                    message=message,
                    app_name="FocusForge",
                    timeout=timeout,
                )
            except Exception:
                logger.debug("Notification failed (plyer not available)", exc_info=True)

        threading.Thread(target=_send, daemon=True).start()

    # ── Convenience methods ──────────────────────────────────────────────

    def focus_started(self, category: str) -> None:
        self.notify("⚡ Focus Started", f"Category: {category}\nLet's get to work!")

    def focus_completed(self, sessions_today: int) -> None:
        self.notify("✅ Focus Complete!", f"Session #{sessions_today} done. Time for a break!")

    def break_started(self, break_type: str) -> None:
        label = "Extended Break" if break_type == "long" else "Short Break"
        self.notify(f"☕ {label}", "Stretch, hydrate, and rest your eyes!")

    def break_completed(self) -> None:
        self.notify("🔔 Break Over", "Ready for another focus session?")

    def daily_goal_achieved(self) -> None:
        self.notify("🎉 Daily Goal Achieved!", "You crushed your daily target! Amazing work!")

    def level_up(self, new_level: int) -> None:
        self.notify("⬆️ Level Up!", f"You reached Level {new_level}! Keep grinding!")

    def achievement_unlocked(self, name: str) -> None:
        self.notify("🏆 Achievement Unlocked!", f'"{name}" — earned through dedication!')

    def streak_milestone(self, days: int) -> None:
        self.notify("🔥 Streak Milestone!", f"{days}-day streak! You're unstoppable!")
