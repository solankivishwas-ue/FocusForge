"""FocusForge — Application-wide constants."""

from __future__ import annotations

import os
from pathlib import Path

# ── App metadata ────────────────────────────────────────────────────────────
APP_NAME: str = "FocusForge"
APP_VERSION: str = "1.0.0"
DB_FILENAME: str = "focusforge.db"
LOG_FILENAME: str = "focusforge.log"

# ── Data directory ──────────────────────────────────────────────────────────
_APPDATA = os.environ.get("APPDATA", os.path.expanduser("~"))
DATA_DIR: Path = Path(_APPDATA) / APP_NAME

# ── Timer defaults (minutes) ───────────────────────────────────────────────
DEFAULT_FOCUS_MINUTES: int = 90
DEFAULT_BREAK_MINUTES: int = 10
DEFAULT_LONG_BREAK_MINUTES: int = 30
SESSIONS_BEFORE_LONG_BREAK: int = 3

# ── XP rewards ──────────────────────────────────────────────────────────────
XP_FOCUS_SESSION: int = 50
XP_BREAK_COMPLETE: int = 10
XP_STREAK_BONUS: int = 100
XP_DAILY_GOAL: int = 250
XP_WEEKLY_GOAL: int = 500

# ── Crash-recovery save interval ────────────────────────────────────────────
STATE_SAVE_INTERVAL_SECONDS: int = 30

# ── Work categories ─────────────────────────────────────────────────────────
CATEGORIES: list[str] = [
    "Python",
    "Django",
    "FastAPI",
    "Flask",
    "PostgreSQL",
    "MySQL",
    "AWS",
    "System Design",
    "DSA",
    "Interview Preparation",
    "Job Applications",
    "Resume Improvement",
    "LinkedIn Networking",
    "Portfolio Project",
    "Open Source Contribution",
    "Learning/Research",
    "Other",
]

# ── Focus-score labels ──────────────────────────────────────────────────────
SCORE_LABELS: dict[tuple[int, int], tuple[str, str]] = {
    (90, 101): ("Elite", "#10b981"),
    (80, 90):  ("Excellent", "#06b6d4"),
    (70, 80):  ("Good", "#7c3aed"),
    (60, 70):  ("Average", "#f59e0b"),
    (0, 60):   ("Needs Improvement", "#ef4444"),
}
