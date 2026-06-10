"""FocusForge — Achievements screen (grid of cards)."""

from __future__ import annotations

import customtkinter as ctk

from src.models.achievement import Achievement
from src.ui.theme import Theme


class AchievementsScreen(ctk.CTkFrame):
    """Grid display of all achievements — unlocked highlighted, locked dimmed."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=Theme.BG_DARK)
        self._app = app
        self._build_ui()

    def _build_ui(self) -> None:
        self._scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._scroll.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(self._scroll, text="🏆  Achievements", font=Theme.FONT_HEADING_LG,
                     text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 6))

        self._summary = ctk.CTkLabel(self._scroll, text="", font=Theme.FONT_SMALL,
                                      text_color=Theme.TEXT_SECONDARY)
        self._summary.pack(anchor="w", pady=(0, 16))

        self._grid = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._grid.pack(fill="both", expand=True)

    def refresh(self) -> None:
        for w in self._grid.winfo_children():
            w.destroy()

        achievements = self._app.gamification_service.get_all_achievements()
        unlocked_count = sum(1 for a in achievements if a.unlocked)
        self._summary.configure(text=f"{unlocked_count} / {len(achievements)} unlocked")

        cols = 3
        for i, ach in enumerate(achievements):
            card = self._make_card(ach)
            r, c = divmod(i, cols)
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")

        for c in range(cols):
            self._grid.columnconfigure(c, weight=1)

    def _make_card(self, ach: Achievement) -> ctk.CTkFrame:
        bg = Theme.BG_CARD if ach.unlocked else Theme.BG_INPUT
        border_color = Theme.PRIMARY if ach.unlocked else Theme.BORDER
        card = ctk.CTkFrame(self._grid, fg_color=bg, corner_radius=Theme.RADIUS_MD,
                            border_width=1, border_color=border_color)
        card.configure(width=200, height=160)
        card.pack_propagate(False)

        # Icon
        icon_color = Theme.TEXT_PRIMARY if ach.unlocked else Theme.TEXT_MUTED
        ctk.CTkLabel(card, text=ach.icon, font=(Theme.FF, 28),
                     text_color=icon_color).pack(pady=(14, 4))

        # Name
        name_color = Theme.TEXT_PRIMARY if ach.unlocked else Theme.TEXT_MUTED
        ctk.CTkLabel(card, text=ach.name, font=Theme.FONT_BODY_BOLD,
                     text_color=name_color).pack()

        # Description
        ctk.CTkLabel(card, text=ach.description, font=Theme.FONT_TINY,
                     text_color=Theme.TEXT_MUTED, wraplength=170).pack(pady=2)

        if ach.unlocked:
            # Unlock date
            when = ach.unlocked_at[:10] if ach.unlocked_at else ""
            ctk.CTkLabel(card, text=f"✅ {when}", font=Theme.FONT_TINY,
                         text_color=Theme.GREEN).pack(pady=(2, 8))
        else:
            # Progress bar
            bar_frame = ctk.CTkFrame(card, fg_color="transparent")
            bar_frame.pack(fill="x", padx=16, pady=(4, 2))
            bar = ctk.CTkProgressBar(bar_frame, height=8, corner_radius=4,
                                      fg_color=Theme.BG_DARK,
                                      progress_color=Theme.PRIMARY_LIGHT)
            bar.pack(fill="x")
            bar.set(ach.progress_pct)

            ctk.CTkLabel(card, text=f"{ach.progress} / {ach.target}",
                         font=Theme.FONT_TINY, text_color=Theme.TEXT_MUTED).pack(pady=(0, 8))

        # Hover
        card.bind("<Enter>", lambda e, c=card: c.configure(fg_color=Theme.BG_HOVER))
        card.bind("<Leave>", lambda e, c=card, bg_=bg: c.configure(fg_color=bg_))

        return card
