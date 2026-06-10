"""FocusForge — Session and Break dataclasses."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class FocusSession:
    id: int | None = None
    category: str = "Python"
    duration_minutes: int = 90
    actual_duration_seconds: int = 0
    started_at: str = ""
    ended_at: str | None = None
    completed: bool = False
    notes: str = ""

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict[str, Any]) -> FocusSession:
        data = dict(row) if not isinstance(row, dict) else row
        return cls(
            id=data.get("id"),
            category=data.get("category", "Python"),
            duration_minutes=data.get("duration_minutes", 90),
            actual_duration_seconds=data.get("actual_duration_seconds", 0),
            started_at=data.get("started_at", ""),
            ended_at=data.get("ended_at"),
            completed=bool(data.get("completed", 0)),
            notes=data.get("notes", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["completed"] = int(self.completed)
        return d


@dataclass
class BreakRecord:
    id: int | None = None
    session_id: int | None = None
    break_type: str = "short"
    duration_minutes: int = 10
    started_at: str = ""
    ended_at: str | None = None
    squats_done: bool = False
    water_done: bool = False
    stretch_done: bool = False
    eye_rest_done: bool = False
    walk_done: bool = False
    challenge_completed: str | None = None
    completed: bool = False

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict[str, Any]) -> BreakRecord:
        data = dict(row) if not isinstance(row, dict) else row
        return cls(
            id=data.get("id"),
            session_id=data.get("session_id"),
            break_type=data.get("break_type", "short"),
            duration_minutes=data.get("duration_minutes", 10),
            started_at=data.get("started_at", ""),
            ended_at=data.get("ended_at"),
            squats_done=bool(data.get("squats_done", 0)),
            water_done=bool(data.get("water_done", 0)),
            stretch_done=bool(data.get("stretch_done", 0)),
            eye_rest_done=bool(data.get("eye_rest_done", 0)),
            walk_done=bool(data.get("walk_done", 0)),
            challenge_completed=data.get("challenge_completed"),
            completed=bool(data.get("completed", 0)),
        )

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        for k in ("squats_done", "water_done", "stretch_done", "eye_rest_done", "walk_done", "completed"):
            d[k] = int(d[k])
        return d
