"""FocusForge — Timer screen (main view)."""

from __future__ import annotations

import customtkinter as ctk

from src.models.enums import SessionState
from src.ui.theme import Theme
from src.ui.components.circular_timer import CircularTimer
from src.ui.components.stats_card import StatsCard
from src.ui.components.xp_bar import XPBar
from src.utils.constants import CATEGORIES
from src.utils.helpers import format_time, format_duration_hours


_STATE_LABELS = {
    SessionState.IDLE: "READY",
    SessionState.FOCUSING: "FOCUSING",
    SessionState.ON_BREAK: "SHORT BREAK",
    SessionState.ON_LONG_BREAK: "LONG BREAK",
    SessionState.PAUSED: "PAUSED",
}


class TimerScreen(ctk.CTkFrame):
    """Primary screen with circular timer, controls, stats, and XP bar."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._build_ui()
        self.refresh_stats()

    # ── UI build ─────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # Scrollable container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=20)

        # ── Top row: category selector + session counter ────────────────
        top = ctk.CTkFrame(container, fg_color="transparent")
        top.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(top, text="Category", font=Theme.FONT_SMALL,
                     text_color=Theme.TEXT_SECONDARY).pack(side="left")

        self._category_var = ctk.StringVar(value="Python")
        self._category_menu = ctk.CTkOptionMenu(
            top, variable=self._category_var, values=CATEGORIES,
            width=200, fg_color=Theme.BG_CARD, button_color=Theme.PRIMARY,
            button_hover_color=Theme.PRIMARY_DARK,
            dropdown_fg_color=Theme.BG_CARD, dropdown_hover_color=Theme.BG_HOVER,
            font=Theme.FONT_BODY, dropdown_font=Theme.FONT_SMALL,
        )
        self._category_menu.pack(side="left", padx=(10, 0))

        self._session_label = ctk.CTkLabel(
            top, text="Session 0", font=Theme.FONT_BODY_BOLD,
            text_color=Theme.CYAN,
        )
        self._session_label.pack(side="right")

        # ── Circular timer ──────────────────────────────────────────────
        timer_frame = ctk.CTkFrame(container, fg_color="transparent")
        timer_frame.pack(pady=20)
        self._timer = CircularTimer(timer_frame, size=280)
        self._timer.pack()

        # ── Control buttons ─────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(pady=10)

        self._start_btn = ctk.CTkButton(
            btn_frame, text="▶  Start Focus", width=150, height=42,
            fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
            font=Theme.FONT_BODY_BOLD, corner_radius=Theme.RADIUS_MD,
            command=self._on_start,
        )
        self._start_btn.pack(side="left", padx=6)

        self._pause_btn = ctk.CTkButton(
            btn_frame, text="⏸  Pause", width=110, height=42,
            fg_color=Theme.BG_CARD, hover_color=Theme.BG_HOVER,
            font=Theme.FONT_BODY, corner_radius=Theme.RADIUS_MD,
            border_width=1, border_color=Theme.BORDER,
            command=self._on_pause, state="disabled",
        )
        self._pause_btn.pack(side="left", padx=6)

        self._stop_btn = ctk.CTkButton(
            btn_frame, text="⏹  Stop", width=110, height=42,
            fg_color=Theme.BG_CARD, hover_color=Theme.RED,
            font=Theme.FONT_BODY, corner_radius=Theme.RADIUS_MD,
            border_width=1, border_color=Theme.BORDER,
            command=self._on_stop, state="disabled",
        )
        self._stop_btn.pack(side="left", padx=6)

        # ── Motivation message ──────────────────────────────────────────
        self._motivation_label = ctk.CTkLabel(
            container, text="", font=Theme.FONT_BODY,
            text_color=Theme.TEXT_SECONDARY, wraplength=500,
        )
        self._motivation_label.pack(pady=(10, 6))
        self._refresh_motivation()

        # ── Stat cards row ──────────────────────────────────────────────
        cards_frame = ctk.CTkFrame(container, fg_color="transparent")
        cards_frame.pack(fill="x", pady=10)
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self._card_today = StatsCard(cards_frame, "🕐", "Today", "0m", Theme.CYAN)
        self._card_today.grid(row=0, column=0, padx=6, sticky="nsew")

        self._card_week = StatsCard(cards_frame, "📅", "This Week", "0m", Theme.GREEN)
        self._card_week.grid(row=0, column=1, padx=6, sticky="nsew")

        self._card_streak = StatsCard(cards_frame, "🔥", "Streak", "0d", Theme.AMBER)
        self._card_streak.grid(row=0, column=2, padx=6, sticky="nsew")

        self._card_score = StatsCard(cards_frame, "⭐", "Score", "0", Theme.PRIMARY_LIGHT)
        self._card_score.grid(row=0, column=3, padx=6, sticky="nsew")

        # ── XP Bar ──────────────────────────────────────────────────────
        self._xp_bar = XPBar(container)
        self._xp_bar.pack(fill="x", pady=(10, 0))

    # ── Timer callbacks (called from app.py on main thread) ──────────

    def on_tick(self, remaining: int, progress: float, state: SessionState) -> None:
        time_text = format_time(remaining)
        label = _STATE_LABELS.get(state, "")
        self._timer.update_display(progress, state, time_text, label)

    def on_state_change(self, state: SessionState) -> None:
        if state == SessionState.IDLE:
            self._start_btn.configure(state="normal", text="▶  Start Focus")
            self._pause_btn.configure(state="disabled", text="⏸  Pause")
            self._stop_btn.configure(state="disabled")
            self._category_menu.configure(state="normal")
            self._timer.update_display(0, SessionState.IDLE, "00:00", "READY")
        elif state == SessionState.FOCUSING:
            self._start_btn.configure(state="disabled")
            self._pause_btn.configure(state="normal", text="⏸  Pause")
            self._stop_btn.configure(state="normal")
            self._category_menu.configure(state="disabled")
        elif state in (SessionState.ON_BREAK, SessionState.ON_LONG_BREAK):
            self._start_btn.configure(state="disabled")
            self._pause_btn.configure(state="normal", text="⏸  Pause")
            self._stop_btn.configure(state="normal")
        elif state == SessionState.PAUSED:
            self._pause_btn.configure(text="▶  Resume")

        self._session_label.configure(
            text=f"Session {self._app.timer_service.session_count}"
        )

    def refresh_stats(self) -> None:
        try:
            today_secs = self._app.session_repo.get_total_focus_seconds_today()
            week_secs = self._app.stats_repo.get_weekly_focus_seconds()
            profile = self._app.gamification_service.get_profile()
            score, label, colour = self._app.score_service.calculate_daily_score()

            self._card_today.update_value(format_duration_hours(today_secs))
            self._card_week.update_value(format_duration_hours(week_secs))
            self._card_streak.update_value(f"{profile.current_streak_days}d")
            self._card_score.update_value(str(score))
            self._xp_bar.update(profile)
            self._session_label.configure(
                text=f"Session {self._app.timer_service.session_count}"
            )
        except Exception:
            pass

    def _refresh_motivation(self) -> None:
        try:
            msg = self._app.motivation_service.get_contextual_message()
            self._motivation_label.configure(text=f"💡 {msg}")
        except Exception:
            self._motivation_label.configure(text="")

    # ── Button handlers ──────────────────────────────────────────────────

    def _on_start(self) -> None:
        state = self._app.timer_service.state
        if state == SessionState.IDLE:
            cat = self._category_var.get()
            self._app.start_focus_session(cat)
            self._refresh_motivation()

    def _on_pause(self) -> None:
        state = self._app.timer_service.state
        if state == SessionState.PAUSED:
            self._app.timer_service.resume()
        elif state in (SessionState.FOCUSING, SessionState.ON_BREAK, SessionState.ON_LONG_BREAK):
            self._app.timer_service.pause()

    def _on_stop(self) -> None:
        self._app.timer_service.stop()
        self.refresh_stats()
        self._refresh_motivation()
