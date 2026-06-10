"""FocusForge — Dashboard overview screen."""

from __future__ import annotations

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.ui.theme import Theme
from src.ui.components.stats_card import StatsCard
from src.ui.components.progress_ring import ProgressRing
from src.utils.helpers import format_duration_hours


class DashboardScreen(ctk.CTkFrame):
    """Overview dashboard with stats, goal progress, chart, and achievements."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._chart_canvas = None
        self._build_ui()

    def _build_ui(self) -> None:
        # Scrollable frame
        self._scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._scroll.pack(fill="both", expand=True, padx=24, pady=16)

        # Title
        ctk.CTkLabel(self._scroll, text="📊  Dashboard", font=Theme.FONT_HEADING_LG,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 16))

        # ── Stat cards ──────────────────────────────────────────────────
        cards = ctk.CTkFrame(self._scroll, fg_color="transparent")
        cards.pack(fill="x", pady=(0, 16))
        cards.columnconfigure((0, 1, 2, 3), weight=1)

        self._c_today = StatsCard(cards, "🕐", "Today", "0m", Theme.CYAN)
        self._c_today.grid(row=0, column=0, padx=6, sticky="nsew")

        self._c_week = StatsCard(cards, "📅", "This Week", "0m", Theme.GREEN)
        self._c_week.grid(row=0, column=1, padx=6, sticky="nsew")

        self._c_streak = StatsCard(cards, "🔥", "Streak", "0d", Theme.AMBER)
        self._c_streak.grid(row=0, column=2, padx=6, sticky="nsew")

        self._c_score = StatsCard(cards, "⭐", "Focus Score", "0", Theme.PRIMARY_LIGHT)
        self._c_score.grid(row=0, column=3, padx=6, sticky="nsew")

        # ── Goal progress ───────────────────────────────────────────────
        goals_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                    corner_radius=Theme.RADIUS_MD)
        goals_frame.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(goals_frame, text="Daily Goal", font=Theme.FONT_SUBHEADING,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(12, 4))

        self._daily_bar = ctk.CTkProgressBar(goals_frame, height=16, corner_radius=8,
                                              fg_color=Theme.BG_INPUT, progress_color=Theme.CYAN)
        self._daily_bar.pack(fill="x", padx=16, pady=4)
        self._daily_bar.set(0)
        self._daily_pct = ctk.CTkLabel(goals_frame, text="0%", font=Theme.FONT_SMALL,
                                        text_color=Theme.TEXT_SECONDARY)
        self._daily_pct.pack(anchor="e", padx=16)

        ctk.CTkLabel(goals_frame, text="Weekly Goal", font=Theme.FONT_SUBHEADING,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(8, 4))

        self._weekly_bar = ctk.CTkProgressBar(goals_frame, height=16, corner_radius=8,
                                               fg_color=Theme.BG_INPUT, progress_color=Theme.GREEN)
        self._weekly_bar.pack(fill="x", padx=16, pady=4)
        self._weekly_bar.set(0)
        self._weekly_pct = ctk.CTkLabel(goals_frame, text="0%", font=Theme.FONT_SMALL,
                                         text_color=Theme.TEXT_SECONDARY)
        self._weekly_pct.pack(anchor="e", padx=16, pady=(0, 12))

        # ── Weekly chart area ───────────────────────────────────────────
        self._chart_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                          corner_radius=Theme.RADIUS_MD, height=280)
        self._chart_frame.pack(fill="x", pady=(0, 16))
        self._chart_frame.pack_propagate(False)

        # ── Motivation ──────────────────────────────────────────────────
        self._motivation = ctk.CTkLabel(
            self._scroll, text="", font=Theme.FONT_BODY,
            text_color=Theme.TEXT_SECONDARY, wraplength=550,
        )
        self._motivation.pack(pady=(0, 8))

        # ── Lifetime stats ──────────────────────────────────────────────
        self._lifetime_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                             corner_radius=Theme.RADIUS_MD)
        self._lifetime_frame.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(self._lifetime_frame, text="⏱  Lifetime Stats",
                     font=Theme.FONT_SUBHEADING, text_color=Theme.TEXT_PRIMARY
                     ).pack(anchor="w", padx=16, pady=(12, 8))
        self._lifetime_text = ctk.CTkLabel(self._lifetime_frame, text="",
                                            font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                                            justify="left", anchor="w")
        self._lifetime_text.pack(anchor="w", padx=16, pady=(0, 12))

    def refresh(self) -> None:
        try:
            self._refresh_stats()
            self._refresh_goals()
            self._refresh_chart()
            self._refresh_lifetime()
            msg = self._app.motivation_service.get_contextual_message()
            self._motivation.configure(text=f"💡 {msg}")
        except Exception:
            pass

    def _refresh_stats(self) -> None:
        today_secs = self._app.session_repo.get_total_focus_seconds_today()
        week_secs = self._app.stats_repo.get_weekly_focus_seconds()
        profile = self._app.gamification_service.get_profile()
        score, label, colour = self._app.score_service.calculate_daily_score()

        self._c_today.update_value(format_duration_hours(today_secs))
        self._c_week.update_value(format_duration_hours(week_secs))
        self._c_streak.update_value(f"{profile.current_streak_days}d")
        self._c_score.update_value(f"{score}")

    def _refresh_goals(self) -> None:
        goals = self._app.settings_repo.get_goal_settings()
        today_secs = self._app.session_repo.get_total_focus_seconds_today()
        week_secs = self._app.stats_repo.get_weekly_focus_seconds()

        daily_goal = float(goals.get("daily_focus_hours", 8)) * 3600
        weekly_goal = float(goals.get("weekly_focus_hours", 40)) * 3600

        d_pct = min(1.0, today_secs / max(1, daily_goal))
        w_pct = min(1.0, week_secs / max(1, weekly_goal))

        self._daily_bar.set(d_pct)
        self._daily_pct.configure(
            text=f"{int(d_pct * 100)}%  ({format_duration_hours(today_secs)} / {format_duration_hours(int(daily_goal))})"
        )
        self._weekly_bar.set(w_pct)
        self._weekly_pct.configure(
            text=f"{int(w_pct * 100)}%  ({format_duration_hours(week_secs)} / {format_duration_hours(int(weekly_goal))})"
        )

    def _refresh_chart(self) -> None:
        for w in self._chart_frame.winfo_children():
            w.destroy()
        try:
            fig = self._app.analytics_service.create_weekly_chart()
            canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
            self._chart_canvas = canvas
        except Exception:
            ctk.CTkLabel(self._chart_frame, text="Chart unavailable",
                         font=Theme.FONT_SMALL, text_color=Theme.TEXT_MUTED).pack(expand=True)

    def _refresh_lifetime(self) -> None:
        stats = self._app.stats_repo.get_lifetime_stats()
        profile = self._app.gamification_service.get_profile()
        lines = [
            f"Total Focus:  {format_duration_hours(stats['lifetime_focus_seconds'])}",
            f"Sessions:  {stats['total_sessions']}   |   Breaks:  {stats['total_breaks']}",
            f"Squats:  {stats['total_squats']}   |   Water:  {stats['total_water']}",
            f"Longest Streak:  {stats['longest_streak']}d   |   Level:  {profile.current_level}",
        ]
        self._lifetime_text.configure(text="\n".join(lines))
