"""FocusForge — XP progress bar with level badge."""

from __future__ import annotations

import customtkinter as ctk

from src.models.user_profile import UserProfile
from src.ui.theme import Theme


class XPBar(ctk.CTkFrame):
    """Horizontal XP bar: [Level badge]  ═══progress═══  XP text."""

    def __init__(self, parent, **kw):
        super().__init__(parent, fg_color=Theme.BG_CARD, corner_radius=Theme.RADIUS_MD, height=50, **kw)

        # Level badge
        self._level_label = ctk.CTkLabel(
            self, text="Lv.1", font=Theme.FONT_BODY_BOLD,
            text_color=Theme.PRIMARY_LIGHT, width=60,
        )
        self._level_label.pack(side="left", padx=(12, 8))

        # Progress bar
        self._bar = ctk.CTkProgressBar(
            self, height=14, corner_radius=7,
            fg_color=Theme.BG_INPUT,
            progress_color=Theme.PRIMARY,
        )
        self._bar.pack(side="left", fill="x", expand=True, padx=4)
        self._bar.set(0)

        # XP text
        self._xp_label = ctk.CTkLabel(
            self, text="0 / 100 XP", font=Theme.FONT_SMALL,
            text_color=Theme.TEXT_SECONDARY, width=120,
        )
        self._xp_label.pack(side="left", padx=(8, 12))

    def update(self, profile: UserProfile) -> None:
        self._level_label.configure(text=f"Lv.{profile.current_level}")
        self._bar.set(profile.xp_progress_in_level)
        self._xp_label.configure(
            text=f"{profile.total_xp} / {profile.xp_for_next_level} XP"
        )
