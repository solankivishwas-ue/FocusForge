"""FocusForge — Standard break dialog with wellness checklist."""

from __future__ import annotations

import customtkinter as ctk
from typing import Callable

from src.ui.theme import Theme
from src.utils.helpers import format_time


class BreakDialog(ctk.CTkToplevel):
    """Modal popup for break periods with a wellness checklist and random challenge."""

    def __init__(
        self,
        parent,
        break_type: str,
        duration_minutes: int,
        checklist: list[tuple[str, str, str]],
        challenge: str,
        on_complete: Callable[[dict], None],
    ) -> None:
        super().__init__(parent)
        self._on_complete = on_complete
        self._break_type = break_type
        self._duration = duration_minutes
        self._remaining = duration_minutes * 60
        self._checklist_vars: dict[str, ctk.BooleanVar] = {}
        self._challenge = challenge
        self._challenge_var = ctk.BooleanVar(value=False)
        self._timer_running = True

        # Window setup
        label = "Extended Break" if break_type == "long" else "Short Break"
        self.title(f"☕ {label} — FocusForge")
        self.geometry("480x620")
        self.resizable(False, False)
        self.configure(fg_color=Theme.BG_DARKEST)
        self.transient(parent)
        self.grab_set()

        # Prevent accidental close
        self.protocol("WM_DELETE_CLOSE", self._on_skip)

        self._build_ui(label, checklist, challenge)
        self._tick()

    def _build_ui(self, label: str, checklist: list, challenge: str) -> None:
        # Container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # Header
        emoji = "🌿" if self._break_type == "long" else "☕"
        ctk.CTkLabel(
            container, text=f"{emoji}  {label}", font=Theme.FONT_HEADING_LG,
            text_color=Theme.TEXT_PRIMARY,
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            container, text="Rest your eyes, move your body, hydrate!",
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_SECONDARY,
        ).pack(pady=(0, 16))

        # Timer display
        timer_frame = ctk.CTkFrame(container, fg_color=Theme.BG_CARD,
                                    corner_radius=Theme.RADIUS_LG)
        timer_frame.pack(pady=(0, 16))

        self._timer_label = ctk.CTkLabel(
            timer_frame, text=format_time(self._remaining),
            font=Theme.FONT_TIMER, text_color=Theme.CYAN,
        )
        self._timer_label.pack(padx=40, pady=16)

        # Progress bar
        self._progress = ctk.CTkProgressBar(
            container, height=6, corner_radius=3,
            fg_color=Theme.BG_INPUT, progress_color=Theme.CYAN,
        )
        self._progress.pack(fill="x", pady=(0, 16))
        self._progress.set(0)

        # Wellness checklist
        checklist_frame = ctk.CTkFrame(container, fg_color=Theme.BG_CARD,
                                        corner_radius=Theme.RADIUS_MD)
        checklist_frame.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            checklist_frame, text="✅  Wellness Checklist",
            font=Theme.FONT_SUBHEADING, text_color=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=(12, 8))

        for key, text, db_field in checklist:
            var = ctk.BooleanVar(value=False)
            self._checklist_vars[db_field] = var
            cb = ctk.CTkCheckBox(
                checklist_frame, text=text, variable=var,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
                border_color=Theme.BORDER,
                command=self._update_complete_btn,
            )
            cb.pack(anchor="w", padx=20, pady=3)

        # Spacer
        ctk.CTkFrame(checklist_frame, fg_color="transparent", height=8).pack()

        # Random challenge
        challenge_frame = ctk.CTkFrame(container, fg_color=Theme.BG_CARD,
                                        corner_radius=Theme.RADIUS_MD)
        challenge_frame.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            challenge_frame, text="🎯  Bonus Challenge",
            font=Theme.FONT_SUBHEADING, text_color=Theme.AMBER,
        ).pack(anchor="w", padx=16, pady=(12, 4))

        cb_challenge = ctk.CTkCheckBox(
            challenge_frame, text=challenge, variable=self._challenge_var,
            font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
            fg_color=Theme.AMBER, hover_color=Theme.PRIMARY_DARK,
            border_color=Theme.BORDER,
            command=self._update_complete_btn,
        )
        cb_challenge.pack(anchor="w", padx=20, pady=(0, 12))

        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(4, 0))

        self._complete_btn = ctk.CTkButton(
            btn_frame, text="✅  Complete Break", width=200, height=42,
            fg_color=Theme.PRIMARY, hover_color=Theme.PRIMARY_DARK,
            font=Theme.FONT_BODY_BOLD, corner_radius=Theme.RADIUS_MD,
            command=self._on_complete_click,
        )
        self._complete_btn.pack(side="left", padx=6)

        self._skip_btn = ctk.CTkButton(
            btn_frame, text="⏩  Skip", width=100, height=42,
            fg_color=Theme.BG_CARD, hover_color=Theme.BG_HOVER,
            font=Theme.FONT_BODY, corner_radius=Theme.RADIUS_MD,
            border_width=1, border_color=Theme.BORDER,
            command=self._on_skip,
        )
        self._skip_btn.pack(side="right", padx=6)

        # Checklist completion counter
        self._counter_label = ctk.CTkLabel(
            container, text="0 / 6 completed", font=Theme.FONT_TINY,
            text_color=Theme.TEXT_MUTED,
        )
        self._counter_label.pack(pady=(8, 0))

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

    def _update_complete_btn(self) -> None:
        done = sum(1 for v in self._checklist_vars.values() if v.get())
        total = len(self._checklist_vars)
        if self._challenge_var.get():
            done += 1
            total += 1
        self._counter_label.configure(text=f"{done} / {total} completed")

    def _get_results(self) -> dict:
        results = {}
        for field, var in self._checklist_vars.items():
            results[field] = 1 if var.get() else 0
        results["challenge_completed"] = self._challenge if self._challenge_var.get() else ""
        return results

    def _on_complete_click(self) -> None:
        self._timer_running = False
        results = self._get_results()
        self._on_complete(results)
        self.grab_release()
        self.destroy()

    def _on_skip(self) -> None:
        self._timer_running = False
        self._on_complete({})
        self.grab_release()
        self.destroy()
