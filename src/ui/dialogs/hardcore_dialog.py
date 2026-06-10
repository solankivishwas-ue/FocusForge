"""FocusForge — Hardcore break dialog (full-screen, mandatory checklist)."""

from __future__ import annotations

import customtkinter as ctk
from typing import Callable

from src.ui.theme import Theme
from src.utils.helpers import format_time


class HardcoreDialog(ctk.CTkToplevel):
    """Full-screen, non-minimisable break that forces wellness compliance.

    All mandatory checklist items must be checked before the user can proceed.
    The window cannot be closed, minimised, or resized.
    """

    MANDATORY_ITEMS: list[tuple[str, str, str]] = [
        ("squats",    "🏋️  Do 10 squats",                     "squats_done"),
        ("water",     "💧  Drink a full glass of water",       "water_done"),
        ("stretch",   "🧘  Full body stretch for 30 seconds",  "stretch_done"),
        ("eye_rest",  "👀  20-20-20: Look 20ft away for 20s",  "eye_rest_done"),
    ]

    def __init__(
        self,
        parent,
        break_type: str,
        duration_minutes: int,
        challenge: str,
        motivation_msg: str,
        on_complete: Callable[[dict], None],
    ) -> None:
        super().__init__(parent)
        self._on_complete = on_complete
        self._break_type = break_type
        self._duration = duration_minutes
        self._remaining = duration_minutes * 60
        self._challenge = challenge
        self._motivation = motivation_msg
        self._vars: dict[str, ctk.BooleanVar] = {}
        self._challenge_var = ctk.BooleanVar(value=False)
        self._timer_running = True

        # Full-screen setup
        self.title("💀 HARDCORE BREAK — FocusForge")
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)
        self.configure(fg_color=Theme.BG_DARKEST)
        self.resizable(False, False)
        self.overrideredirect(False)

        # Block close / minimise
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._tick()

    def _build_ui(self) -> None:
        # Centered content
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.place(relx=0.5, rely=0.5, anchor="center")

        # Skull header
        ctk.CTkLabel(
            outer, text="💀", font=(Theme.FF, 64),
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            outer, text="HARDCORE BREAK", font=(Theme.FF, 36, "bold"),
            text_color=Theme.RED,
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            outer, text="You MUST complete all items before returning to work.",
            font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
        ).pack(pady=(0, 24))

        # Timer
        timer_card = ctk.CTkFrame(outer, fg_color=Theme.BG_CARD,
                                   corner_radius=Theme.RADIUS_LG)
        timer_card.pack(pady=(0, 24))

        self._timer_label = ctk.CTkLabel(
            timer_card, text=format_time(self._remaining),
            font=(Theme.FF, 52, "bold"), text_color=Theme.RED,
        )
        self._timer_label.pack(padx=60, pady=20)

        # Progress bar
        self._progress = ctk.CTkProgressBar(
            outer, width=500, height=8, corner_radius=4,
            fg_color=Theme.BG_INPUT, progress_color=Theme.RED,
        )
        self._progress.pack(pady=(0, 24))
        self._progress.set(0)

        # Mandatory checklist
        checklist_card = ctk.CTkFrame(outer, fg_color=Theme.BG_CARD,
                                       corner_radius=Theme.RADIUS_MD)
        checklist_card.pack(fill="x", padx=40, pady=(0, 16))

        ctk.CTkLabel(
            checklist_card, text="⚠️  MANDATORY — Complete ALL items",
            font=Theme.FONT_SUBHEADING, text_color=Theme.RED,
        ).pack(anchor="w", padx=20, pady=(16, 10))

        for key, text, db_field in self.MANDATORY_ITEMS:
            var = ctk.BooleanVar(value=False)
            self._vars[db_field] = var
            cb = ctk.CTkCheckBox(
                checklist_card, text=text, variable=var,
                font=(Theme.FF, 16), text_color=Theme.TEXT_PRIMARY,
                fg_color=Theme.RED, hover_color=Theme.PRIMARY_DARK,
                border_color=Theme.BORDER,
                command=self._update_state,
            )
            cb.pack(anchor="w", padx=30, pady=6)

        ctk.CTkFrame(checklist_card, fg_color="transparent", height=12).pack()

        # Challenge
        challenge_card = ctk.CTkFrame(outer, fg_color=Theme.BG_CARD,
                                       corner_radius=Theme.RADIUS_MD)
        challenge_card.pack(fill="x", padx=40, pady=(0, 16))

        ctk.CTkLabel(
            challenge_card, text="🎯  Bonus Challenge (Extra XP!)",
            font=Theme.FONT_SUBHEADING, text_color=Theme.AMBER,
        ).pack(anchor="w", padx=20, pady=(16, 6))

        ctk.CTkCheckBox(
            challenge_card, text=self._challenge, variable=self._challenge_var,
            font=(Theme.FF, 15), text_color=Theme.TEXT_SECONDARY,
            fg_color=Theme.AMBER, hover_color=Theme.PRIMARY_DARK,
            border_color=Theme.BORDER,
        ).pack(anchor="w", padx=30, pady=(0, 16))

        # Motivation message
        ctk.CTkLabel(
            outer, text=f"💡 {self._motivation}",
            font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
            wraplength=500,
        ).pack(pady=(0, 20))

        # Status + Button
        self._status = ctk.CTkLabel(
            outer, text="Complete all mandatory items to continue ⬆️",
            font=Theme.FONT_BODY_BOLD, text_color=Theme.RED,
        )
        self._status.pack(pady=(0, 12))

        self._done_btn = ctk.CTkButton(
            outer, text="🔒  Locked — Complete checklist",
            width=320, height=48,
            fg_color=Theme.BG_CARD, hover_color=Theme.BG_HOVER,
            font=(Theme.FF, 16, "bold"), corner_radius=Theme.RADIUS_MD,
            border_width=1, border_color=Theme.BORDER,
            state="disabled", command=self._on_done,
        )
        self._done_btn.pack()

    def _tick(self) -> None:
        if not self._timer_running:
            return
        if self._remaining > 0:
            self._remaining -= 1
            self._timer_label.configure(text=format_time(self._remaining))
            total = self._duration * 60
            self._progress.set(1.0 - (self._remaining / max(1, total)))
            self.after(1000, self._tick)
        else:
            self._timer_label.configure(text="00:00", text_color=Theme.GREEN)
            self._progress.set(1.0)
            self._update_state()

    def _update_state(self) -> None:
        all_done = all(v.get() for v in self._vars.values())
        if all_done:
            self._done_btn.configure(
                text="✅  Return to Focus!",
                fg_color=Theme.GREEN, hover_color=Theme.PRIMARY,
                state="normal",
            )
            self._status.configure(
                text="All items complete! You're a machine! 💪",
                text_color=Theme.GREEN,
            )
        else:
            remaining = sum(1 for v in self._vars.values() if not v.get())
            self._done_btn.configure(
                text=f"🔒  {remaining} item{'s' if remaining != 1 else ''} remaining",
                fg_color=Theme.BG_CARD, state="disabled",
            )
            self._status.configure(
                text="Complete all mandatory items to continue ⬆️",
                text_color=Theme.RED,
            )

    def _on_done(self) -> None:
        self._timer_running = False
        results = {field: 1 for field in self._vars}
        results["challenge_completed"] = self._challenge if self._challenge_var.get() else ""
        self._on_complete(results)
        self.attributes("-fullscreen", False)
        self.grab_release()
        self.destroy()
