"""FocusForge — Animated circular countdown timer (Canvas widget)."""

from __future__ import annotations

import math
import customtkinter as ctk

from src.models.enums import SessionState
from src.ui.theme import Theme


class CircularTimer(ctk.CTkCanvas):
    """Animated arc-style countdown timer drawn on a Canvas."""

    _STATE_COLORS = {
        SessionState.FOCUSING:      Theme.PRIMARY,
        SessionState.ON_BREAK:      Theme.CYAN,
        SessionState.ON_LONG_BREAK: Theme.GREEN,
        SessionState.PAUSED:        Theme.AMBER,
        SessionState.IDLE:          Theme.TEXT_MUTED,
    }

    def __init__(self, parent, size: int = 280, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=Theme.BG_DARK, highlightthickness=0, **kw)
        self._size = size
        self._progress = 0.0
        self._state = SessionState.IDLE
        self._time_text = "00:00"
        self._label_text = "READY"
        self._pulse_phase = 0
        self._draw()

    # ── Public API ───────────────────────────────────────────────────────

    def set_progress(self, progress: float, state: SessionState) -> None:
        self._progress = max(0.0, min(1.0, progress))
        self._state = state
        self._draw()

    def set_time_text(self, text: str) -> None:
        self._time_text = text
        self._draw()

    def set_label_text(self, text: str) -> None:
        self._label_text = text
        self._draw()

    def update_display(self, progress: float, state: SessionState, time_text: str, label: str) -> None:
        self._progress = max(0.0, min(1.0, progress))
        self._state = state
        self._time_text = time_text
        self._label_text = label
        self._draw()

    # ── Drawing ──────────────────────────────────────────────────────────

    def _draw(self) -> None:
        self.delete("all")
        cx = cy = self._size / 2
        r = self._size / 2 - 20
        lw = 8
        colour = self._STATE_COLORS.get(self._state, Theme.TEXT_MUTED)

        # Background ring
        self._draw_arc(cx, cy, r, 0, 360, Theme.BORDER, lw)

        # Glow (wider, semi-transparent)
        if self._progress > 0:
            extent = self._progress * 360
            self._draw_arc(cx, cy, r, 90, extent, colour, lw + 6, stipple="gray25")

        # Main progress arc
        if self._progress > 0:
            extent = self._progress * 360
            self._draw_arc(cx, cy, r, 90, extent, colour, lw)

        # Dot at arc tip
        if self._progress > 0 and self._state != SessionState.IDLE:
            angle_rad = math.radians(90 - self._progress * 360)
            dx = cx + r * math.cos(angle_rad)
            dy = cy - r * math.sin(angle_rad)
            dot_r = 6
            self.create_oval(dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r,
                             fill=colour, outline="", tags="dot")

        # Time text
        self.create_text(cx, cy - 8, text=self._time_text,
                         font=Theme.FONT_TIMER, fill=Theme.TEXT_PRIMARY,
                         tags="time")

        # State label
        self.create_text(cx, cy + 35, text=self._label_text,
                         font=Theme.FONT_SMALL, fill=colour, tags="label")

    def _draw_arc(self, cx, cy, r, start_angle, extent, colour, width, stipple=""):
        x0 = cx - r
        y0 = cy - r
        x1 = cx + r
        y1 = cy + r
        kw = {}
        if stipple:
            kw["stipple"] = stipple
        self.create_arc(
            x0, y0, x1, y1,
            start=start_angle, extent=-extent,
            style="arc", outline=colour, width=width, **kw
        )
