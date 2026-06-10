"""FocusForge — Coloured category pill badge."""

from __future__ import annotations

import customtkinter as ctk
from src.ui.theme import Theme


class CategoryBadge(ctk.CTkFrame):
    """Small coloured pill showing a category name."""

    def __init__(self, parent, category: str, **kw):
        color = Theme.CATEGORY_COLORS.get(category, Theme.TEXT_MUTED)
        super().__init__(parent, fg_color=color, corner_radius=12,
                         height=26, **kw)
        self.pack_propagate(False)
        lbl = ctk.CTkLabel(self, text=f"  {category}  ",
                            font=Theme.FONT_TINY,
                            text_color="#ffffff")
        lbl.pack(expand=True)
