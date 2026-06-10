"""FocusForge — Core timer engine (threaded countdown)."""

from __future__ import annotations

import json
import logging
import threading
import time
from typing import Callable

from src.models.enums import SessionState, BreakType
from src.models.session import FocusSession, BreakRecord
from src.utils.helpers import now_str, today_str
from src.utils.constants import STATE_SAVE_INTERVAL_SECONDS

logger = logging.getLogger("focusforge.timer")

Callback = Callable[..., None]


class TimerService:
    """Threaded countdown timer with state machine and crash recovery."""

    def __init__(
        self,
        session_repo,
        stats_repo,
        settings_repo,
        on_tick: Callback,
        on_state_change: Callback,
        on_session_complete: Callback,
        on_break_complete: Callback,
    ) -> None:
        self._session_repo = session_repo
        self._stats_repo = stats_repo
        self._settings_repo = settings_repo

        self._on_tick = on_tick
        self._on_state_change = on_state_change
        self._on_session_complete = on_session_complete
        self._on_break_complete = on_break_complete

        self._state = SessionState.IDLE
        self._remaining_seconds: int = 0
        self._total_seconds: int = 0
        self._current_session_id: int | None = None
        self._current_break_id: int | None = None
        self._session_count: int = 0
        self._current_category: str = "Python"

        self._timer_thread: threading.Thread | None = None
        self._running = False
        self._paused = False
        self._lock = threading.Lock()
        self._stop_event = threading.Event()

    # ── Properties ───────────────────────────────────────────────────────

    @property
    def state(self) -> SessionState:
        return self._state

    @property
    def remaining_seconds(self) -> int:
        return self._remaining_seconds

    @property
    def total_seconds(self) -> int:
        return self._total_seconds

    @property
    def progress(self) -> float:
        if self._total_seconds <= 0:
            return 0.0
        return 1.0 - (self._remaining_seconds / self._total_seconds)

    @property
    def session_count(self) -> int:
        return self._session_count

    @property
    def current_category(self) -> str:
        return self._current_category

    @property
    def is_running(self) -> bool:
        return self._running and not self._paused

    # ── Actions ──────────────────────────────────────────────────────────

    def start_focus(self, category: str) -> None:
        if self._state not in (SessionState.IDLE,):
            logger.warning("Cannot start focus in state %s", self._state)
            return

        settings = self._settings_repo.get_timer_settings()
        minutes = settings["focus_minutes"]
        self._current_category = category
        self._total_seconds = minutes * 60
        self._remaining_seconds = self._total_seconds

        session = FocusSession(
            category=category,
            duration_minutes=minutes,
            started_at=now_str(),
        )
        self._current_session_id = self._session_repo.create_session(session)
        self._set_state(SessionState.FOCUSING)
        self._start_thread()
        logger.info("Focus started — %s (%d min)", category, minutes)

    def start_break(self) -> None:
        settings = self._settings_repo.get_timer_settings()
        sb = settings["sessions_before_long_break"]

        if self._session_count > 0 and self._session_count % sb == 0:
            break_type = BreakType.LONG
            minutes = settings["long_break_minutes"]
        else:
            break_type = BreakType.SHORT
            minutes = settings["break_minutes"]

        self._total_seconds = minutes * 60
        self._remaining_seconds = self._total_seconds

        brk = BreakRecord(
            session_id=self._current_session_id,
            break_type=break_type.value,
            duration_minutes=minutes,
            started_at=now_str(),
        )
        self._current_break_id = self._session_repo.create_break(brk)

        new_state = SessionState.ON_LONG_BREAK if break_type == BreakType.LONG else SessionState.ON_BREAK
        self._set_state(new_state)
        self._start_thread()
        logger.info("Break started — %s (%d min)", break_type.value, minutes)

    def pause(self) -> None:
        if self._state in (SessionState.FOCUSING, SessionState.ON_BREAK, SessionState.ON_LONG_BREAK):
            self._paused = True
            self._set_state(SessionState.PAUSED)
            logger.info("Timer paused at %d s remaining.", self._remaining_seconds)

    def resume(self) -> None:
        if self._state == SessionState.PAUSED:
            self._paused = False
            prev = self._stats_repo.get_app_state("pre_pause_state")
            if prev == "ON_BREAK":
                self._set_state(SessionState.ON_BREAK)
            elif prev == "ON_LONG_BREAK":
                self._set_state(SessionState.ON_LONG_BREAK)
            else:
                self._set_state(SessionState.FOCUSING)
            logger.info("Timer resumed.")

    def stop(self) -> None:
        self._stop_event.set()
        self._running = False
        self._paused = False
        if self._timer_thread and self._timer_thread.is_alive():
            self._timer_thread.join(timeout=2)
        self._set_state(SessionState.IDLE)
        self._remaining_seconds = 0
        self._total_seconds = 0
        self._stats_repo.clear_app_state()
        logger.info("Timer stopped.")

    # ── Internal ─────────────────────────────────────────────────────────

    def _set_state(self, new_state: SessionState) -> None:
        old = self._state
        if old == SessionState.PAUSED and new_state != SessionState.PAUSED:
            pass
        elif new_state == SessionState.PAUSED:
            self._stats_repo.save_app_state("pre_pause_state", old.name)
        self._state = new_state
        try:
            self._on_state_change(new_state)
        except Exception:
            logger.exception("Error in on_state_change callback")

    def _start_thread(self) -> None:
        self._running = True
        self._paused = False
        self._stop_event.clear()
        self._timer_thread = threading.Thread(target=self._run_timer, daemon=True)
        self._timer_thread.start()

    def _run_timer(self) -> None:
        last_save = time.time()
        while self._running and self._remaining_seconds > 0:
            if self._stop_event.is_set():
                return
            if self._paused:
                time.sleep(0.2)
                continue

            time.sleep(1)
            with self._lock:
                self._remaining_seconds = max(0, self._remaining_seconds - 1)

            try:
                self._on_tick(self._remaining_seconds, self.progress, self._state)
            except Exception:
                logger.exception("Error in on_tick callback")

            if time.time() - last_save >= STATE_SAVE_INTERVAL_SECONDS:
                self.save_state()
                last_save = time.time()

        if not self._stop_event.is_set():
            self._on_timer_complete()

    def _on_timer_complete(self) -> None:
        if self._state == SessionState.FOCUSING:
            self._complete_focus()
        elif self._state in (SessionState.ON_BREAK, SessionState.ON_LONG_BREAK):
            self._complete_break()

    def _complete_focus(self) -> None:
        duration = self._total_seconds
        if self._current_session_id is not None:
            self._session_repo.complete_session(
                self._current_session_id, duration, now_str()
            )
        self._session_count += 1
        self._stats_repo.add_lifetime_focus(duration)
        self._stats_repo.increment_daily_field(today_str(), "focus_seconds", duration)
        self._stats_repo.increment_daily_field(today_str(), "sessions_completed")
        self._stats_repo.update_streak()
        self._running = False
        self._set_state(SessionState.IDLE)
        logger.info("Focus session #%d completed (%d s).", self._session_count, duration)
        try:
            self._on_session_complete()
        except Exception:
            logger.exception("Error in on_session_complete callback")

    def _complete_break(self) -> None:
        self._stats_repo.increment_daily_field(today_str(), "breaks_completed")
        self._running = False
        self._set_state(SessionState.IDLE)
        logger.info("Break completed.")
        try:
            self._on_break_complete()
        except Exception:
            logger.exception("Error in on_break_complete callback")

    # ── Persistence ──────────────────────────────────────────────────────

    def save_state(self) -> None:
        try:
            state = {
                "state": self._state.name,
                "remaining": self._remaining_seconds,
                "total": self._total_seconds,
                "session_id": self._current_session_id,
                "break_id": self._current_break_id,
                "session_count": self._session_count,
                "category": self._current_category,
            }
            self._stats_repo.save_app_state("timer_state", json.dumps(state))
        except Exception:
            logger.exception("Failed to save timer state")

    def restore_state(self) -> bool:
        try:
            raw = self._stats_repo.get_app_state("timer_state")
            if not raw:
                return False
            state = json.loads(raw)
            self._remaining_seconds = state.get("remaining", 0)
            self._total_seconds = state.get("total", 0)
            self._current_session_id = state.get("session_id")
            self._current_break_id = state.get("break_id")
            self._session_count = state.get("session_count", 0)
            self._current_category = state.get("category", "Python")

            saved_state = state.get("state", "IDLE")
            if saved_state == "FOCUSING" and self._remaining_seconds > 0:
                self._set_state(SessionState.FOCUSING)
                self._start_thread()
                logger.info("Restored focus session with %d s remaining.", self._remaining_seconds)
                return True
            elif saved_state in ("ON_BREAK", "ON_LONG_BREAK") and self._remaining_seconds > 0:
                self._set_state(SessionState[saved_state])
                self._start_thread()
                logger.info("Restored break with %d s remaining.", self._remaining_seconds)
                return True
            else:
                self._stats_repo.clear_app_state()
                return False
        except Exception:
            logger.exception("Failed to restore timer state")
            self._stats_repo.clear_app_state()
            return False
