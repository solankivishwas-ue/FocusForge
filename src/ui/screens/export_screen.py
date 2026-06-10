"""FocusForge — Export screen with date range, format selector, and export buttons."""

from __future__ import annotations

import customtkinter as ctk
from tkinter import filedialog
from datetime import date, timedelta

from src.ui.theme import Theme
from src.utils.helpers import get_data_dir


class ExportScreen(ctk.CTkFrame):
    """Export session data in CSV, Excel, or JSON formats."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._build_ui()

    def _build_ui(self) -> None:
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(scroll, text="📤  Export Data", font=Theme.FONT_HEADING_LG,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 6))

        ctk.CTkLabel(scroll, text="Export your productivity data for analysis or backup.",
                     font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY
                     ).pack(anchor="w", pady=(0, 20))

        # ── Date range ──────────────────────────────────────────────────
        self._section(scroll, "📅  Date Range")

        range_frame = ctk.CTkFrame(scroll, fg_color=Theme.BG_CARD,
                                    corner_radius=Theme.RADIUS_MD)
        range_frame.pack(fill="x", pady=(0, 16))

        self._range_var = ctk.StringVar(value="Last 30 Days")
        ranges = ["Last 7 Days", "Last 30 Days", "Last 90 Days",
                  "Last 6 Months", "Last Year", "All Time"]

        for rng in ranges:
            rb = ctk.CTkRadioButton(
                range_frame, text=rng, variable=self._range_var, value=rng,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
                border_color=Theme.BORDER,
            )
            rb.pack(anchor="w", padx=20, pady=4)

        ctk.CTkFrame(range_frame, fg_color="transparent", height=8).pack()

        # ── Data type ───────────────────────────────────────────────────
        self._section(scroll, "📋  Data to Export")

        data_frame = ctk.CTkFrame(scroll, fg_color=Theme.BG_CARD,
                                   corner_radius=Theme.RADIUS_MD)
        data_frame.pack(fill="x", pady=(0, 16))

        self._data_var = ctk.StringVar(value="Sessions")
        data_types = ["Sessions", "Category Report", "Full Productivity Report"]

        for dt in data_types:
            rb = ctk.CTkRadioButton(
                data_frame, text=dt, variable=self._data_var, value=dt,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                fg_color=Theme.CYAN, hover_color=Theme.PRIMARY_DARK,
                border_color=Theme.BORDER,
            )
            rb.pack(anchor="w", padx=20, pady=4)

        ctk.CTkFrame(data_frame, fg_color="transparent", height=8).pack()

        # ── Format ──────────────────────────────────────────────────────
        self._section(scroll, "📁  Export Format")

        fmt_frame = ctk.CTkFrame(scroll, fg_color=Theme.BG_CARD,
                                  corner_radius=Theme.RADIUS_MD)
        fmt_frame.pack(fill="x", pady=(0, 20))

        self._fmt_var = ctk.StringVar(value="CSV")
        fmts = [
            ("CSV", "📄  Comma-separated values (.csv)"),
            ("Excel", "📊  Excel workbook (.xlsx)"),
            ("JSON", "🔧  JSON data (.json)"),
        ]

        for val, label in fmts:
            rb = ctk.CTkRadioButton(
                fmt_frame, text=label, variable=self._fmt_var, value=val,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                fg_color=Theme.GREEN, hover_color=Theme.PRIMARY_DARK,
                border_color=Theme.BORDER,
            )
            rb.pack(anchor="w", padx=20, pady=4)

        ctk.CTkFrame(fmt_frame, fg_color="transparent", height=8).pack()

        # ── Export button ───────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x")

        ctk.CTkButton(
            btn_frame, text="📤  Export Now", width=220, height=48,
            fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
            font=Theme.FONT_BODY_BOLD, corner_radius=Theme.RADIUS_MD,
            command=self._on_export,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame, text="📂  Open Export Folder", width=200, height=48,
            fg_color=Theme.BG_CARD, hover_color=Theme.BG_HOVER,
            font=Theme.FONT_BODY, corner_radius=Theme.RADIUS_MD,
            border_width=1, border_color=Theme.BORDER,
            command=self._open_folder,
        ).pack(side="left", padx=6)

        # Status
        self._status = ctk.CTkLabel(scroll, text="", font=Theme.FONT_BODY,
                                     text_color=Theme.GREEN)
        self._status.pack(pady=16)

    def _section(self, parent, title: str) -> None:
        ctk.CTkLabel(parent, text=title, font=Theme.FONT_SUBHEADING,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(12, 6))

    def _get_date_range(self) -> tuple[str | None, str | None]:
        rng = self._range_var.get()
        today = date.today()
        mapping = {
            "Last 7 Days":    7,
            "Last 30 Days":   30,
            "Last 90 Days":   90,
            "Last 6 Months":  180,
            "Last Year":      365,
        }
        if rng == "All Time":
            return None, None
        days = mapping.get(rng, 30)
        start = (today - timedelta(days=days)).isoformat()
        return start, today.isoformat()

    def _on_export(self) -> None:
        fmt = self._fmt_var.get()
        data_type = self._data_var.get()
        start, end = self._get_date_range()

        ext_map = {"CSV": ".csv", "Excel": ".xlsx", "JSON": ".json"}
        ext = ext_map.get(fmt, ".csv")

        default_dir = str(get_data_dir() / "exports")
        filepath = filedialog.asksaveasfilename(
            title=f"Export {data_type}",
            initialdir=default_dir,
            defaultextension=ext,
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx"),
                ("JSON files", "*.json"),
                ("All files", "*.*"),
            ],
        )
        if not filepath:
            return

        try:
            es = self._app.export_service
            if data_type == "Sessions":
                if fmt == "CSV":
                    es.export_sessions_csv(filepath, start, end)
                elif fmt == "Excel":
                    es.export_sessions_excel(filepath, start, end)
                else:
                    es.export_sessions_json(filepath, start, end)
            elif data_type == "Category Report":
                days = self._range_days()
                if fmt == "CSV":
                    es.export_category_report_csv(filepath, days)
                elif fmt == "Excel":
                    es.export_category_report_excel(filepath, days)
                else:
                    es.export_sessions_json(filepath, start, end)
            elif data_type == "Full Productivity Report":
                es.export_productivity_report_json(filepath)

            self._status.configure(
                text=f"✅ Exported successfully to {filepath}",
                text_color=Theme.GREEN,
            )
        except Exception as e:
            self._status.configure(
                text=f"❌ Export failed: {e}",
                text_color=Theme.RED,
            )

        self.after(8000, lambda: self._status.configure(text=""))

    def _range_days(self) -> int:
        mapping = {
            "Last 7 Days": 7, "Last 30 Days": 30, "Last 90 Days": 90,
            "Last 6 Months": 180, "Last Year": 365, "All Time": 3650,
        }
        return mapping.get(self._range_var.get(), 30)

    def _open_folder(self) -> None:
        import subprocess, sys
        folder = str(get_data_dir() / "exports")
        if sys.platform == "win32":
            subprocess.Popen(["explorer", folder])

    def refresh(self) -> None:
        pass
