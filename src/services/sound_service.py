"""FocusForge — Sound playback via winsound."""

from __future__ import annotations

import logging
import threading
import sys

logger = logging.getLogger("focusforge.sound")


class SoundService:
    """Multi-tone sound effects using Windows built-in winsound.Beep."""

    def __init__(self) -> None:
        self._enabled = True
        self._available = sys.platform == "win32"

    @property
    def enabled(self) -> bool:
        return self._enabled and self._available

    @enabled.setter
    def enabled(self, value: bool) -> None:
        self._enabled = value

    def _play_async(self, tones: list[tuple[int, int]]) -> None:
        """Play a sequence of (frequency_hz, duration_ms) in a background thread."""
        if not self.enabled:
            return

        def _play():
            try:
                import winsound
                for freq, dur in tones:
                    winsound.Beep(freq, dur)
            except Exception:
                logger.debug("Sound playback failed", exc_info=True)

        threading.Thread(target=_play, daemon=True).start()

    # ── Sound effects ────────────────────────────────────────────────────

    def play_start(self) -> None:
        """Simple confirmation blip."""
        self._play_async([(600, 120), (800, 120)])

    def play_focus_complete(self) -> None:
        """Pleasant ascending chime — C5, E5, G5."""
        self._play_async([(523, 180), (659, 180), (784, 300)])

    def play_break_complete(self) -> None:
        """Gentle two-tone bell."""
        self._play_async([(700, 200), (880, 250)])

    def play_achievement(self) -> None:
        """Triumphant fanfare — C5, E5, G5, C6."""
        self._play_async([(523, 150), (659, 150), (784, 150), (1047, 350)])

    def play_level_up(self) -> None:
        """Epic ascending arpeggio."""
        self._play_async([
            (440, 100), (554, 100), (659, 100),
            (880, 100), (1047, 100), (1319, 300),
        ])

    def play_warning(self) -> None:
        """Gentle reminder ping."""
        self._play_async([(440, 300)])
