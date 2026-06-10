"""FocusForge — Analytics service with Matplotlib charting."""

from __future__ import annotations

import logging
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from src.utils.helpers import today_str, days_ago_str, start_of_week_str, start_of_month_str, format_duration_hours

logger = logging.getLogger("focusforge.analytics")

# ── Palette ──────────────────────────────────────────────────────────────────
_BG      = "#0f0f1a"
_CARD    = "#1a1a2e"
_TEXT    = "#e2e8f0"
_MUTED   = "#64748b"
_GRID    = "#2a2a3e"
_PURPLE  = "#7c3aed"
_CYAN    = "#06b6d4"
_GREEN   = "#10b981"
_AMBER   = "#f59e0b"
_RED     = "#ef4444"
_PINK    = "#ec4899"
_BLUE    = "#3b82f6"

_CAT_COLORS = [
    "#7c3aed", "#06b6d4", "#10b981", "#f59e0b", "#ef4444",
    "#ec4899", "#3b82f6", "#8b5cf6", "#14b8a6", "#f97316",
    "#a855f7", "#22c55e", "#eab308", "#64748b", "#e11d48",
    "#0ea5e9", "#6366f1",
]


class AnalyticsService:
    """Statistics aggregation and Matplotlib chart generation."""

    def __init__(self, session_repo, stats_repo) -> None:
        self._sess = session_repo
        self._stats = stats_repo

    # ── Summaries ────────────────────────────────────────────────────────

    def get_today_summary(self) -> dict:
        today = today_str()
        ds = self._stats.get_or_create_daily_stats(today)
        return {
            "focus_seconds": ds.get("focus_seconds", 0),
            "sessions": ds.get("sessions_completed", 0),
            "breaks": ds.get("breaks_completed", 0),
            "squats": ds.get("squats_done", 0),
            "focus_score": ds.get("focus_score", 0),
            "xp_earned": ds.get("xp_earned", 0),
        }

    def get_weekly_summary(self) -> dict:
        start = start_of_week_str()
        end = today_str()
        rows = self._stats.get_daily_stats_range(start, end)
        return {
            "focus_seconds": sum(r.get("focus_seconds", 0) for r in rows),
            "sessions": sum(r.get("sessions_completed", 0) for r in rows),
            "breaks": sum(r.get("breaks_completed", 0) for r in rows),
            "squats": sum(r.get("squats_done", 0) for r in rows),
        }

    def get_monthly_summary(self) -> dict:
        start = start_of_month_str()
        end = today_str()
        rows = self._stats.get_daily_stats_range(start, end)
        return {
            "focus_seconds": sum(r.get("focus_seconds", 0) for r in rows),
            "sessions": sum(r.get("sessions_completed", 0) for r in rows),
        }

    def get_category_breakdown(self, days: int = 30) -> dict[str, int]:
        start = days_ago_str(days)
        end = today_str()
        return self._sess.get_category_breakdown(start, end)

    # ── Charts ───────────────────────────────────────────────────────────

    def create_weekly_chart(self) -> Figure:
        """Bar chart: Mon–Sun focus hours for the current week."""
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        days_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        hours: list[float] = []

        for i in range(7):
            d = (monday + timedelta(days=i)).isoformat()
            ds = self._stats.get_or_create_daily_stats(d)
            hours.append(ds.get("focus_seconds", 0) / 3600)

        fig, ax = plt.subplots(figsize=(7, 3.5))
        self._apply_dark_theme(fig, ax)

        bars = ax.bar(days_labels, hours, color=_PURPLE, width=0.55,
                      edgecolor="none", zorder=3)

        # Highlight today
        today_idx = today.weekday()
        if 0 <= today_idx < 7:
            bars[today_idx].set_color(_CYAN)

        ax.set_ylabel("Hours", color=_MUTED, fontsize=10)
        ax.set_title("This Week", color=_TEXT, fontsize=14, fontweight="bold", pad=12)
        ax.set_ylim(bottom=0)
        fig.tight_layout()
        return fig

    def create_monthly_chart(self) -> Figure:
        """Line chart: daily focus hours for past 30 days."""
        days_data: list[float] = []
        labels: list[str] = []

        for i in range(29, -1, -1):
            d = (date.today() - timedelta(days=i)).isoformat()
            ds = self._stats.get_or_create_daily_stats(d)
            days_data.append(ds.get("focus_seconds", 0) / 3600)
            labels.append(str(date.today() - timedelta(days=i))[-2:])  # day number

        fig, ax = plt.subplots(figsize=(7, 3.5))
        self._apply_dark_theme(fig, ax)

        ax.fill_between(range(30), days_data, alpha=0.15, color=_CYAN)
        ax.plot(range(30), days_data, color=_CYAN, linewidth=2, marker="", zorder=3)

        # Rolling 7-day average
        avg: list[float] = []
        for i in range(30):
            window = days_data[max(0, i - 6): i + 1]
            avg.append(sum(window) / len(window))
        ax.plot(range(30), avg, color=_AMBER, linewidth=1.5, linestyle="--", alpha=0.7, label="7-day avg")

        ax.set_xticks(range(0, 30, 5))
        ax.set_xticklabels([labels[i] for i in range(0, 30, 5)])
        ax.set_ylabel("Hours", color=_MUTED, fontsize=10)
        ax.set_title("Last 30 Days", color=_TEXT, fontsize=14, fontweight="bold", pad=12)
        ax.legend(facecolor=_CARD, edgecolor=_GRID, labelcolor=_TEXT, fontsize=9)
        ax.set_ylim(bottom=0)
        fig.tight_layout()
        return fig

    def create_category_chart(self, days: int = 30) -> Figure:
        """Donut chart: time distribution by category."""
        breakdown = self.get_category_breakdown(days)
        if not breakdown:
            breakdown = {"No data yet": 1}

        labels = list(breakdown.keys())
        values = [v / 3600 for v in breakdown.values()]
        colors = _CAT_COLORS[: len(labels)]

        fig, ax = plt.subplots(figsize=(5, 5))
        fig.patch.set_facecolor(_BG)
        ax.set_facecolor(_BG)

        wedges, texts, autotexts = ax.pie(
            values,
            labels=None,
            autopct=lambda p: f"{p:.0f}%" if p > 5 else "",
            colors=colors,
            startangle=90,
            pctdistance=0.8,
            wedgeprops=dict(width=0.4, edgecolor=_BG, linewidth=2),
        )
        for t in autotexts:
            t.set_color(_TEXT)
            t.set_fontsize(9)

        # Legend
        legend_labels = [f"{l} ({v:.1f}h)" for l, v in zip(labels, values)]
        leg = ax.legend(wedges, legend_labels, loc="center left", bbox_to_anchor=(1, 0.5),
                        fontsize=9, frameon=True, facecolor=_CARD, edgecolor=_GRID, labelcolor=_TEXT)

        ax.set_title("Where Did Your Time Go?", color=_TEXT, fontsize=14, fontweight="bold", pad=12)
        fig.tight_layout()
        return fig

    def create_trend_chart(self, days: int = 14) -> Figure:
        """Focus score trend over N days."""
        scores: list[int] = []
        labels: list[str] = []
        for i in range(days - 1, -1, -1):
            d = (date.today() - timedelta(days=i)).isoformat()
            ds = self._stats.get_or_create_daily_stats(d)
            scores.append(ds.get("focus_score", 0))
            labels.append(d[-5:])  # MM-DD

        fig, ax = plt.subplots(figsize=(7, 3))
        self._apply_dark_theme(fig, ax)

        ax.fill_between(range(days), scores, alpha=0.15, color=_GREEN)
        ax.plot(range(days), scores, color=_GREEN, linewidth=2.5, marker="o", markersize=4, zorder=3)
        ax.axhline(y=80, color=_AMBER, linestyle="--", linewidth=1, alpha=0.5, label="Excellent")
        ax.axhline(y=60, color=_RED, linestyle="--", linewidth=1, alpha=0.3, label="Average")

        ax.set_xticks(range(0, days, max(1, days // 7)))
        ax.set_xticklabels([labels[i] for i in range(0, days, max(1, days // 7))], rotation=30)
        ax.set_ylabel("Score", color=_MUTED, fontsize=10)
        ax.set_title("Focus Score Trend", color=_TEXT, fontsize=14, fontweight="bold", pad=12)
        ax.set_ylim(0, 105)
        ax.legend(facecolor=_CARD, edgecolor=_GRID, labelcolor=_TEXT, fontsize=9)
        fig.tight_layout()
        return fig

    # ── Shared styling ───────────────────────────────────────────────────

    @staticmethod
    def _apply_dark_theme(fig: Figure, ax) -> None:
        fig.patch.set_facecolor(_BG)
        ax.set_facecolor(_BG)
        ax.tick_params(colors=_MUTED, labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(_GRID)
        ax.spines["bottom"].set_color(_GRID)
        ax.grid(axis="y", color=_GRID, linewidth=0.5, alpha=0.5)
        ax.set_axisbelow(True)
