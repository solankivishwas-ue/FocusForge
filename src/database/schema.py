"""FocusForge — Database schema, migrations, and seeding."""

from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path

from src.models.achievement import ACHIEVEMENT_DEFINITIONS
from src.utils.helpers import now_str

logger = logging.getLogger("focusforge.db.schema")

SCHEMA_VERSION = 1

# ── Table DDL ────────────────────────────────────────────────────────────────

_TABLES: dict[str, str] = {
    "schema_version": """
        CREATE TABLE IF NOT EXISTS schema_version (
            version   INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
    """,
    "sessions": """
        CREATE TABLE IF NOT EXISTS sessions (
            id                     INTEGER PRIMARY KEY AUTOINCREMENT,
            category               TEXT    NOT NULL,
            duration_minutes       INTEGER NOT NULL,
            actual_duration_seconds INTEGER DEFAULT 0,
            started_at             TEXT    NOT NULL,
            ended_at               TEXT,
            completed              INTEGER DEFAULT 0,
            notes                  TEXT    DEFAULT ''
        )
    """,
    "breaks": """
        CREATE TABLE IF NOT EXISTS breaks (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id          INTEGER REFERENCES sessions(id),
            break_type          TEXT    NOT NULL,
            duration_minutes    INTEGER NOT NULL,
            started_at          TEXT    NOT NULL,
            ended_at            TEXT,
            squats_done         INTEGER DEFAULT 0,
            water_done          INTEGER DEFAULT 0,
            stretch_done        INTEGER DEFAULT 0,
            eye_rest_done       INTEGER DEFAULT 0,
            walk_done           INTEGER DEFAULT 0,
            challenge_completed TEXT,
            completed           INTEGER DEFAULT 0
        )
    """,
    "user_profile": """
        CREATE TABLE IF NOT EXISTS user_profile (
            id                     INTEGER PRIMARY KEY CHECK (id = 1),
            total_xp               INTEGER DEFAULT 0,
            current_level          INTEGER DEFAULT 1,
            current_streak_days    INTEGER DEFAULT 0,
            longest_streak_days    INTEGER DEFAULT 0,
            last_active_date       TEXT,
            total_squats           INTEGER DEFAULT 0,
            total_water_reminders  INTEGER DEFAULT 0,
            lifetime_focus_seconds INTEGER DEFAULT 0,
            created_at             TEXT NOT NULL
        )
    """,
    "achievements": """
        CREATE TABLE IF NOT EXISTS achievements (
            id          TEXT PRIMARY KEY,
            name        TEXT    NOT NULL,
            description TEXT    NOT NULL,
            icon        TEXT    DEFAULT '🏅',
            xp_reward   INTEGER DEFAULT 0,
            unlocked    INTEGER DEFAULT 0,
            unlocked_at TEXT,
            progress    INTEGER DEFAULT 0,
            target      INTEGER DEFAULT 1
        )
    """,
    "settings": """
        CREATE TABLE IF NOT EXISTS settings (
            key        TEXT PRIMARY KEY,
            value      TEXT NOT NULL,
            updated_at TEXT
        )
    """,
    "daily_stats": """
        CREATE TABLE IF NOT EXISTS daily_stats (
            date                TEXT PRIMARY KEY,
            focus_seconds       INTEGER DEFAULT 0,
            sessions_completed  INTEGER DEFAULT 0,
            breaks_completed    INTEGER DEFAULT 0,
            squats_done         INTEGER DEFAULT 0,
            water_done          INTEGER DEFAULT 0,
            focus_score         INTEGER DEFAULT 0,
            xp_earned           INTEGER DEFAULT 0
        )
    """,
    "app_state": """
        CREATE TABLE IF NOT EXISTS app_state (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """,
}


# ── Public API ───────────────────────────────────────────────────────────────

def initialize_schema(conn: sqlite3.Connection) -> None:
    """Create all tables and seed data if this is the first run."""
    for ddl in _TABLES.values():
        conn.execute(ddl)
    conn.commit()

    # Check schema version
    row = conn.execute(
        "SELECT MAX(version) FROM schema_version"
    ).fetchone()
    current = row[0] if row and row[0] is not None else 0

    if current < SCHEMA_VERSION:
        _apply_migrations(conn, current)

    _seed_user_profile(conn)
    _seed_achievements(conn)
    _seed_default_settings(conn)
    logger.info("Schema initialised (v%d).", SCHEMA_VERSION)


# ── Migrations ───────────────────────────────────────────────────────────────

def _apply_migrations(conn: sqlite3.Connection, from_version: int) -> None:
    """Apply incremental migrations from *from_version* to SCHEMA_VERSION."""
    # v0 → v1: initial schema (tables already created above)
    if from_version < 1:
        conn.execute(
            "INSERT OR REPLACE INTO schema_version (version, applied_at) VALUES (?, ?)",
            (1, now_str()),
        )
        conn.commit()
    logger.info("Migrated schema from v%d → v%d.", from_version, SCHEMA_VERSION)


# ── Seeding ──────────────────────────────────────────────────────────────────

def _seed_user_profile(conn: sqlite3.Connection) -> None:
    exists = conn.execute("SELECT 1 FROM user_profile WHERE id=1").fetchone()
    if not exists:
        conn.execute(
            "INSERT INTO user_profile (id, created_at) VALUES (1, ?)",
            (now_str(),),
        )
        conn.commit()


def _seed_achievements(conn: sqlite3.Connection) -> None:
    for ach in ACHIEVEMENT_DEFINITIONS:
        exists = conn.execute(
            "SELECT 1 FROM achievements WHERE id=?", (ach.id,)
        ).fetchone()
        if not exists:
            conn.execute(
                """INSERT INTO achievements (id, name, description, icon, xp_reward, target)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (ach.id, ach.name, ach.description, ach.icon, ach.xp_reward, ach.target),
            )
    conn.commit()


def _seed_default_settings(conn: sqlite3.Connection) -> None:
    """Insert default settings only if they don't already exist."""
    defaults = {
        "focus_minutes": "90",
        "break_minutes": "10",
        "long_break_minutes": "30",
        "sessions_before_long_break": "3",
        "daily_focus_hours": "8",
        "weekly_focus_hours": "40",
        "daily_sessions": "5",
        "notifications_enabled": "1",
        "sound_enabled": "1",
        "hardcore_mode": "0",
        "theme": "dark",
    }
    for key, value in defaults.items():
        exists = conn.execute("SELECT 1 FROM settings WHERE key=?", (key,)).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?)",
                (key, value, now_str()),
            )
    conn.commit()
