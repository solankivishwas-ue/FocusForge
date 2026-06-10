"""FocusForge — Analytics screen with charts and category breakdown."""

from __future__ import annotations

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.ui.theme import Theme
from src.ui.components.category_badge import CategoryBadge
from src.utils.helpers import format_duration_hours


class AnalyticsScreen(ctk.CTkFrame):
    """Multiple charts and a 'Where did your time go?' category table."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._canvases: list = []
        self._build_ui()

    def _build_ui(self) -> None:
        self._scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._scroll.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(self._scroll, text="📈  Analytics", font=Theme.FONT_HEADING_LG,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 16))

        # Period selector
        period_frame = ctk.CTkFrame(self._scroll, fg_color="transparent")
        period_frame.pack(anchor="w", pady=(0, 12))
        self._period_var = ctk.StringVar(value="30")
        for label, val in [("7 days", "7"), ("30 days", "30"), ("90 days", "90")]:
            ctk.CTkRadioButton(
                period_frame, text=label, variable=self._period_var, value=val,
                font=Theme.FONT_SMALL, text_color=Theme.TEXT_SECONDARY,
                fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
                command=self.refresh,
            ).pack(side="left", padx=(0, 16))

        # Chart containers
        self._monthly_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                            corner_radius=Theme.RADIUS_MD, height=280)
        self._monthly_frame.pack(fill="x", pady=(0, 16))
        self._monthly_frame.pack_propagate(False)

        self._category_chart_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                                    corner_radius=Theme.RADIUS_MD, height=380)
        self._category_chart_frame.pack(fill="x", pady=(0, 16))
        self._category_chart_frame.pack_propagate(False)

        self._trend_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                          corner_radius=Theme.RADIUS_MD, height=260)
        self._trend_frame.pack(fill="x", pady=(0, 16))
        self._trend_frame.pack_propagate(False)

        # Category breakdown table
        ctk.CTkLabel(self._scroll, text="📋  Where Did Your Time Go?",
                     font=Theme.FONT_SUBHEADING, text_color=Theme.TEXT_PRIMARY
                     ).pack(anchor="w", pady=(0, 8))
        self._table_frame = ctk.CTkFrame(self._scroll, fg_color=Theme.BG_CARD,
                                          corner_radius=Theme.RADIUS_MD)
        self._table_frame.pack(fill="x", pady=(0, 16))

    def refresh(self) -> None:
        days = int(self._period_var.get())
        self._refresh_charts(days)
        self._refresh_category_table(days)

    def _refresh_charts(self, days: int) -> None:
        for canvas in self._canvases:
            try:
                canvas.get_tk_widget().destroy()
            except Exception:
                pass
        self._canvases.clear()

        charts = [
            (self._monthly_frame, self._app.analytics_service.create_monthly_chart),
            (self._category_chart_frame, lambda: self._app.analytics_service.create_category_chart(days)),
            (self._trend_frame, lambda: self._app.analytics_service.create_trend_chart(days)),
        ]
        for frame, create_fn in charts:
            for w in frame.winfo_children():
                w.destroy()
            try:
                fig = create_fn()
                canvas = FigureCanvasTkAgg(fig, master=frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
                self._canvases.append(canvas)
            except Exception:
                ctk.CTkLabel(frame, text="Not enough data yet",
                             font=Theme.FONT_SMALL, text_color=Theme.TEXT_MUTED).pack(expand=True)

    def _refresh_category_table(self, days: int) -> None:
        for w in self._table_frame.winfo_children():
            w.destroy()

        breakdown = self._app.analytics_service.get_category_breakdown(days)
        if not breakdown:
            ctk.CTkLabel(self._table_frame, text="No data yet",
                         font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED
                         ).pack(pady=20)
            return

        total = max(1, sum(breakdown.values()))

        # Header
        header = ctk.CTkFrame(self._table_frame, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(12, 4))
        header.columnconfigure(0, weight=3)
        header.columnconfigure(1, weight=1)
        header.columnconfigure(2, weight=2)
        ctk.CTkLabel(header, text="Category", font=Theme.FONT_SMALL,
                     text_color=Theme.TEXT_MUTED).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Time", font=Theme.FONT_SMALL,
                     text_color=Theme.TEXT_MUTED).grid(row=0, column=1, sticky="e")
        ctk.CTkLabel(header, text="Share", font=Theme.FONT_SMALL,
                     text_color=Theme.TEXT_MUTED).grid(row=0, column=2, sticky="e")

        for i, (cat, secs) in enumerate(breakdown.items()):
            pct = secs / total * 100
            row = ctk.CTkFrame(self._table_frame, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=3)
            row.columnconfigure(0, weight=3)
            row.columnconfigure(1, weight=1)
            row.columnconfigure(2, weight=2)

            badge = CategoryBadge(row, cat)
            badge.grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(row, text=format_duration_hours(secs),
                         font=Theme.FONT_BODY, text_color=Theme.TEXT_PRIMARY
                         ).grid(row=0, column=1, sticky="e")

            bar_frame = ctk.CTkFrame(row, fg_color="transparent")
            bar_frame.grid(row=0, column=2, sticky="e", padx=(10, 0))
            bar = ctk.CTkProgressBar(bar_frame, width=100, height=10, corner_radius=5,
                                      fg_color=Theme.BG_INPUT,
                                      progress_color=Theme.CATEGORY_COLORS.get(cat, Theme.PRIMARY))
            bar.pack(side="left")
            bar.set(min(1.0, pct / 100))
            ctk.CTkLabel(bar_frame, text=f"{pct:.0f}%", font=Theme.FONT_TINY,
                         text_color=Theme.TEXT_MUTED).pack(side="left", padx=(6, 0))

        # Bottom padding
        ctk.CTkFrame(self._table_frame, fg_color="transparent", height=8).pack()
