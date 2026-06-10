"""FocusForge — Achievement definitions."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Any


@dataclass
class Achievement:
    id: str
    name: str
    description: str
    icon: str
    xp_reward: int
    unlocked: bool = False
    unlocked_at: str | None = None
    progress: int = 0
    target: int = 1

    @property
    def progress_pct(self) -> float:
        if self.target <= 0:
            return 1.0
        return min(1.0, self.progress / self.target)

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict[str, Any]) -> Achievement:
        data = dict(row) if not isinstance(row, dict) else row
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            icon=data.get("icon", "🏅"),
            xp_reward=data.get("xp_reward", 0),
            unlocked=bool(data.get("unlocked", 0)),
            unlocked_at=data.get("unlocked_at"),
            progress=data.get("progress", 0),
            target=data.get("target", 1),
        )


# ── Default achievements ────────────────────────────────────────────────────

ACHIEVEMENT_DEFINITIONS: list[Achievement] = [
    Achievement("first_focus",     "First Focus",        "Complete your first focus session",            "🎯", 50,   target=1),
    Achievement("triple_threat",   "Triple Threat",      "Complete 3 sessions in a day",                 "⚡", 100,  target=3),
    Achievement("marathon_coder",  "Marathon Coder",     "Complete 10 sessions in a day",                "🏃", 200,  target=10),
    Achievement("week_warrior",    "7-Day Warrior",      "Maintain a 7-day streak",                      "🔥", 300,  target=7),
    Achievement("two_week_blaze",  "Two-Week Blaze",     "Maintain a 14-day streak",                     "💪", 500,  target=14),
    Achievement("month_master",    "Monthly Master",     "Maintain a 30-day streak",                     "👑", 1000, target=30),
    Achievement("century",         "Century Club",       "Complete 100 focus sessions",                  "💯", 500,  target=100),
    Achievement("500_club",        "500 Club",           "Complete 500 focus sessions",                  "🏆", 1500, target=500),
    Achievement("squat_starter",   "Squat Starter",      "Complete 100 squats total",                    "🦵", 200,  target=100),
    Achievement("squat_master",    "Squat Master",       "Complete 1 000 squats total",                  "💪", 750,  target=1000),
    Achievement("hydrated",        "Stay Hydrated",      "Complete 50 water reminders",                  "💧", 150,  target=50),
    Achievement("deep_work_10",    "Deep Worker",        "Accumulate 10 hours of focus",                 "🧠", 200,  target=36_000),
    Achievement("deep_work_50",    "Deep Work Expert",   "Accumulate 50 hours of focus",                 "🎓", 500,  target=180_000),
    Achievement("deep_work_100",   "Deep Work Master",   "Accumulate 100 hours of focus",                "🏅", 1000, target=360_000),
    Achievement("deep_work_500",   "Deep Work Legend",   "Accumulate 500 hours of focus",                "⭐", 3000, target=1_800_000),
    Achievement("early_bird",      "Early Bird",         "Start a session before 7 AM",                  "🌅", 100,  target=1),
    Achievement("night_owl",       "Night Owl",          "Complete a session after 10 PM",               "🦉", 100,  target=1),
    Achievement("all_rounder",     "All-Rounder",        "Use 10 different categories",                  "🌈", 300,  target=10),
    Achievement("level_5",         "Rising Star",        "Reach Level 5",                                "⬆️", 200,  target=5),
    Achievement("level_10",        "Veteran",            "Reach Level 10",                               "🌟", 500,  target=10),
    Achievement("level_20",        "Elite Coder",        "Reach Level 20",                               "💎", 1000, target=20),
    Achievement("perfect_day",     "Perfect Day",        "Achieve a Focus Score of 90+",                 "✨", 250,  target=1),
    Achievement("break_master",    "Break Master",       "Complete 50 breaks with full checklist",       "🧘", 300,  target=50),
]
