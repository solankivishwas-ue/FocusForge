"""FocusForge — Small circular progress ring."""

from __future__ import annotations

import customtkinter as ctk
from src.ui.theme import Theme


class ProgressRing(ctk.CTkCanvas):
    """Compact circular progress indicator with centre text."""

    def __init__(self, parent, size: int = 70, color: str = Theme.PRIMARY, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=Theme.BG_CARD, highlightthickness=0, **kw)
        self._size = size
        self._color = color
        self._progress = 0.0
        self._label = "0%"
        self._draw()

    def set_progress(self, progress: float, label: str = "") -> None:
        self._progress = max(0.0, min(1.0, progress))
        self._label = label or f"{int(self._progress * 100)}%"
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        cx = cy = self._size / 2
        r = self._size / 2 - 8
        lw = 5

        # Background ring
        self._draw_arc(cx, cy, r, 0, 360, Theme.BORDER, lw)

        # Progress arc
        if self._progress > 0:
            extent = self._progress * 360
            self._draw_arc(cx, cy, r, 90, extent, self._color, lw)

        # Centre label
        self.create_text(cx, cy, text=self._label,
                         font=Theme.FONT_TINY, fill=Theme.TEXT_PRIMARY)

    def _draw_arc(self, cx, cy, r, start, extent, colour, width):
        self.create_arc(cx - r, cy - r, cx + r, cy + r,
                        start=start, extent=-extent,
                        style="arc", outline=colour, width=width)
