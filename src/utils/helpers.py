"""FocusForge — Utility helpers."""

from __future__ import annotations

from datetime import datetime, date, timedelta
from pathlib import Path

from src.utils.constants import DATA_DIR


# ── Time formatting ─────────────────────────────────────────────────────────

def format_time(seconds: int) -> str:
    """Return *MM:SS* or *HH:MM:SS* depending on magnitude."""
    if seconds < 0:
        seconds = 0
    h, remainder = divmod(seconds, 3600)
    m, s = divmod(remainder, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def format_duration_hours(seconds: int) -> str:
    """Return a human string like ``2h 30m``."""
    if seconds < 0:
        seconds = 0
    h = seconds // 3600
    m = (seconds % 3600) // 60
    if h == 0:
        return f"{m}m"
    if m == 0:
        return f"{h}h"
    return f"{h}h {m}m"


def seconds_to_minutes(s: int) -> float:
    return round(s / 60, 1)


# ── Paths ────────────────────────────────────────────────────────────────────

def get_data_dir() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR


def get_db_path() -> Path:
    return get_data_dir() / "focusforge.db"


def get_log_dir() -> Path:
    d = get_data_dir() / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def ensure_directories() -> None:
    """Create every directory the app needs."""
    get_data_dir()
    get_log_dir()
    (get_data_dir() / "exports").mkdir(parents=True, exist_ok=True)


# ── Date helpers ─────────────────────────────────────────────────────────────

def today_str() -> str:
    return date.today().isoformat()


def now_str() -> str:
    return datetime.now().isoformat(timespec="seconds")


def start_of_week_str() -> str:
    """Monday of the current ISO week."""
    d = date.today()
    monday = d - timedelta(days=d.weekday())
    return monday.isoformat()


def start_of_month_str() -> str:
    return date.today().replace(day=1).isoformat()


def days_ago_str(n: int) -> str:
    return (date.today() - timedelta(days=n)).isoformat()
