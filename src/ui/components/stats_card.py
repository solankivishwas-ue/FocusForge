"""FocusForge — Reusable stat-display card."""

from __future__ import annotations

import customtkinter as ctk
from src.ui.theme import Theme


class StatsCard(ctk.CTkFrame):
    """Small card displaying: emoji, big value, label below."""

    def __init__(self, parent, icon: str, label: str, value: str,
                 color: str | None = None, **kw):
        super().__init__(parent, fg_color=Theme.BG_CARD,
                         corner_radius=Theme.RADIUS_MD, **kw)
        self.configure(width=130, height=110)
        self.pack_propagate(False)

        accent = color or Theme.PRIMARY_LIGHT

        self._icon = ctk.CTkLabel(self, text=icon, font=(Theme.FF, 22), text_color=accent)
        self._icon.pack(pady=(14, 2))

        self._value = ctk.CTkLabel(self, text=value, font=Theme.FONT_HEADING,
                                    text_color=Theme.TEXT_PRIMARY)
        self._value.pack()

        self._label = ctk.CTkLabel(self, text=label, font=Theme.FONT_TINY,
                                    text_color=Theme.TEXT_MUTED)
        self._label.pack(pady=(0, 10))

        # Hover effect
        self.bind("<Enter>", lambda e: self.configure(fg_color=Theme.BG_HOVER))
        self.bind("<Leave>", lambda e: self.configure(fg_color=Theme.BG_CARD))

    def update_value(self, value: str) -> None:
        self._value.configure(text=value)
