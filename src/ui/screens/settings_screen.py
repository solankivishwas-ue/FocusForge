"""FocusForge — Settings screen."""

from __future__ import annotations

import customtkinter as ctk

from src.ui.theme import Theme


class SettingsScreen(ctk.CTkFrame):
    """User-configurable settings organised in sections."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._build_ui()
        self._load_values()

    def _build_ui(self) -> None:
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(scroll, text="⚙️  Settings", font=Theme.FONT_HEADING_LG,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 20))

        # ── Timer Section ────────────────────────────────────────────────
        self._section(scroll, "⏱  Timer")

        self._focus_var = ctk.IntVar(value=90)
        self._slider_row(scroll, "Focus Duration (min)", self._focus_var, 15, 180)

        self._break_var = ctk.IntVar(value=10)
        self._slider_row(scroll, "Break Duration (min)", self._break_var, 3, 30)

        self._long_break_var = ctk.IntVar(value=30)
        self._slider_row(scroll, "Long Break Duration (min)", self._long_break_var, 10, 60)

        self._sessions_var = ctk.IntVar(value=3)
        self._slider_row(scroll, "Sessions Before Long Break", self._sessions_var, 2, 6)

        # ── Goals Section ────────────────────────────────────────────────
        self._section(scroll, "🎯  Goals")

        self._daily_hours_var = ctk.DoubleVar(value=8.0)
        self._slider_row(scroll, "Daily Focus Hours", self._daily_hours_var, 1, 16, resolution=0.5)

        self._weekly_hours_var = ctk.DoubleVar(value=40.0)
        self._slider_row(scroll, "Weekly Focus Hours", self._weekly_hours_var, 5, 80, resolution=1.0)

        self._daily_sessions_var = ctk.IntVar(value=5)
        self._slider_row(scroll, "Daily Sessions Goal", self._daily_sessions_var, 1, 20)

        # ── Notifications ────────────────────────────────────────────────
        self._section(scroll, "🔔  Notifications")

        self._notif_var = ctk.BooleanVar(value=True)
        self._toggle_row(scroll, "Desktop Notifications", self._notif_var)

        self._sound_var = ctk.BooleanVar(value=True)
        self._toggle_row(scroll, "Sound Effects", self._sound_var)

        # ── Mode ─────────────────────────────────────────────────────────
        self._section(scroll, "💀  Hardcore Mode")

        self._hardcore_var = ctk.BooleanVar(value=False)
        self._toggle_row(scroll, "Enable Hardcore Break Mode", self._hardcore_var)

        ctk.CTkLabel(scroll, text="Full-screen break window that can't be minimised.\n"
                     "All wellness items must be completed before continuing.",
                     font=Theme.FONT_TINY, text_color=Theme.TEXT_MUTED,
                     justify="left").pack(anchor="w", padx=20, pady=(0, 12))

        # ── Save button ─────────────────────────────────────────────────
        ctk.CTkButton(
            scroll, text="💾  Save Settings", width=200, height=42,
            fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
            font=Theme.FONT_BODY_BOLD, corner_radius=Theme.RADIUS_MD,
            command=self._save,
        ).pack(pady=20)

        self._status = ctk.CTkLabel(scroll, text="", font=Theme.FONT_SMALL,
                                     text_color=Theme.GREEN)
        self._status.pack()

    # ── Helper builders ──────────────────────────────────────────────────

    def _section(self, parent, title: str) -> None:
        ctk.CTkLabel(parent, text=title, font=Theme.FONT_SUBHEADING,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(16, 6))
        # Divider
        ctk.CTkFrame(parent, fg_color=Theme.BORDER, height=1).pack(fill="x", pady=(0, 8))

    def _slider_row(self, parent, label: str, var, low, high, resolution=1) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=4)

        ctk.CTkLabel(row, text=label, font=Theme.FONT_BODY,
                     text_color=Theme.TEXT_SECONDARY, width=220, anchor="w").pack(side="left")

        val_label = ctk.CTkLabel(row, text=str(var.get()), font=Theme.FONT_BODY_BOLD,
                                  text_color=Theme.CYAN, width=50)
        val_label.pack(side="right")

        def _on_slide(v):
            if isinstance(var, ctk.IntVar):
                var.set(int(float(v)))
                val_label.configure(text=str(int(float(v))))
            else:
                var.set(round(float(v), 1))
                val_label.configure(text=str(round(float(v), 1)))

        slider = ctk.CTkSlider(
            row, from_=low, to=high, number_of_steps=int((high - low) / resolution),
            fg_color=Theme.BG_INPUT, progress_color=Theme.PRIMARY,
            button_color=Theme.PRIMARY_LIGHT, button_hover_color=Theme.PRIMARY,
            command=_on_slide, width=250,
        )
        slider.set(var.get())
        slider.pack(side="right", padx=10)

    def _toggle_row(self, parent, label: str, var: ctk.BooleanVar) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=4)

        ctk.CTkLabel(row, text=label, font=Theme.FONT_BODY,
                     text_color=Theme.TEXT_SECONDARY, anchor="w").pack(side="left")

        switch = ctk.CTkSwitch(
            row, text="", variable=var,
            fg_color=Theme.BG_INPUT, progress_color=Theme.PRIMARY,
            button_color=Theme.PRIMARY_LIGHT, button_hover_color=Theme.PRIMARY,
        )
        switch.pack(side="right")

    # ── Load / Save ──────────────────────────────────────────────────────

    def _load_values(self) -> None:
        s = self._app.settings_repo
        ts = s.get_timer_settings()
        gs = s.get_goal_settings()

        self._focus_var.set(ts["focus_minutes"])
        self._break_var.set(ts["break_minutes"])
        self._long_break_var.set(ts["long_break_minutes"])
        self._sessions_var.set(ts["sessions_before_long_break"])
        self._daily_hours_var.set(float(gs.get("daily_focus_hours", 8)))
        self._weekly_hours_var.set(float(gs.get("weekly_focus_hours", 40)))
        self._daily_sessions_var.set(int(gs.get("daily_sessions", 5)))
        self._notif_var.set(s.get_bool("notifications_enabled", True))
        self._sound_var.set(s.get_bool("sound_enabled", True))
        self._hardcore_var.set(s.get_bool("hardcore_mode", False))

    def _save(self) -> None:
        s = self._app.settings_repo
        s.save_timer_settings(
            self._focus_var.get(),
            self._break_var.get(),
            self._long_break_var.get(),
            self._sessions_var.get(),
        )
        s.save_goal_settings(
            self._daily_hours_var.get(),
            self._weekly_hours_var.get(),
            self._daily_sessions_var.get(),
        )
        s.set("notifications_enabled", "1" if self._notif_var.get() else "0")
        s.set("sound_enabled", "1" if self._sound_var.get() else "0")
        s.set("hardcore_mode", "1" if self._hardcore_var.get() else "0")

        # Apply immediately
        self._app.notification_service.enabled = self._notif_var.get()
        self._app.sound_service.enabled = self._sound_var.get()

        self._status.configure(text="✅ Settings saved!", text_color=Theme.GREEN)
        self.after(3000, lambda: self._status.configure(text=""))

    def refresh(self) -> None:
        self._load_values()
