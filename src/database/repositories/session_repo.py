"""FocusForge — Session & break repository."""

from __future__ import annotations

from src.database.repositories.base_repo import BaseRepository
from src.models.session import FocusSession, BreakRecord
from src.utils.helpers import today_str


class SessionRepository(BaseRepository):
    """CRUD + aggregation queries for sessions and breaks."""

    # ── Sessions ─────────────────────────────────────────────────────────

    def create_session(self, session: FocusSession) -> int:
        cur = self._execute(
            """INSERT INTO sessions
               (category, duration_minutes, actual_duration_seconds,
                started_at, ended_at, completed, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                session.category,
                session.duration_minutes,
                session.actual_duration_seconds,
                session.started_at,
                session.ended_at,
                int(session.completed),
                session.notes,
            ),
        )
        return cur.lastrowid  # type: ignore[return-value]

    def update_session(self, session: FocusSession) -> None:
        self._execute(
            """UPDATE sessions
               SET category=?, duration_minutes=?, actual_duration_seconds=?,
                   started_at=?, ended_at=?, completed=?, notes=?
               WHERE id=?""",
            (
                session.category,
                session.duration_minutes,
                session.actual_duration_seconds,
                session.started_at,
                session.ended_at,
                int(session.completed),
                session.notes,
                session.id,
            ),
        )

    def complete_session(self, session_id: int, actual_seconds: int, ended_at: str) -> None:
        self._execute(
            "UPDATE sessions SET actual_duration_seconds=?, ended_at=?, completed=1 WHERE id=?",
            (actual_seconds, ended_at, session_id),
        )

    def get_session(self, session_id: int) -> FocusSession | None:
        row = self._fetch_one("SELECT * FROM sessions WHERE id=?", (session_id,))
        return FocusSession.from_row(row) if row else None

    def get_sessions_by_date(self, date_str: str) -> list[FocusSession]:
        rows = self._fetch_all(
            "SELECT * FROM sessions WHERE DATE(started_at)=? ORDER BY started_at",
            (date_str,),
        )
        return [FocusSession.from_row(r) for r in rows]

    def get_sessions_in_range(self, start: str, end: str) -> list[FocusSession]:
        rows = self._fetch_all(
            "SELECT * FROM sessions WHERE DATE(started_at) BETWEEN ? AND ? ORDER BY started_at",
            (start, end),
        )
        return [FocusSession.from_row(r) for r in rows]

    def get_sessions_by_category(self, category: str, start: str, end: str) -> list[FocusSession]:
        rows = self._fetch_all(
            """SELECT * FROM sessions
               WHERE category=? AND DATE(started_at) BETWEEN ? AND ?
               ORDER BY started_at""",
            (category, start, end),
        )
        return [FocusSession.from_row(r) for r in rows]

    def count_completed_today(self) -> int:
        return self._fetch_value(
            "SELECT COUNT(*) FROM sessions WHERE DATE(started_at)=? AND completed=1",
            (today_str(),),
            default=0,
        )

    def get_total_focus_seconds_today(self) -> int:
        return self._fetch_value(
            "SELECT COALESCE(SUM(actual_duration_seconds),0) FROM sessions WHERE DATE(started_at)=? AND completed=1",
            (today_str(),),
            default=0,
        )

    def get_total_focus_seconds_in_range(self, start: str, end: str) -> int:
        return self._fetch_value(
            "SELECT COALESCE(SUM(actual_duration_seconds),0) FROM sessions WHERE DATE(started_at) BETWEEN ? AND ? AND completed=1",
            (start, end),
            default=0,
        )

    def get_category_breakdown(self, start: str, end: str) -> dict[str, int]:
        rows = self._fetch_all(
            """SELECT category, COALESCE(SUM(actual_duration_seconds),0) as total
               FROM sessions
               WHERE DATE(started_at) BETWEEN ? AND ? AND completed=1
               GROUP BY category ORDER BY total DESC""",
            (start, end),
        )
        return {r["category"]: r["total"] for r in rows}

    def get_all_sessions(self, limit: int = 200) -> list[FocusSession]:
        rows = self._fetch_all(
            "SELECT * FROM sessions ORDER BY started_at DESC LIMIT ?", (limit,)
        )
        return [FocusSession.from_row(r) for r in rows]

    def get_distinct_categories_used(self) -> list[str]:
        rows = self._fetch_all("SELECT DISTINCT category FROM sessions WHERE completed=1")
        return [r["category"] for r in rows]

    def count_total_completed(self) -> int:
        return self._fetch_value(
            "SELECT COUNT(*) FROM sessions WHERE completed=1", default=0
        )

    # ── Breaks ───────────────────────────────────────────────────────────

    def create_break(self, brk: BreakRecord) -> int:
        cur = self._execute(
            """INSERT INTO breaks
               (session_id, break_type, duration_minutes, started_at, ended_at,
                squats_done, water_done, stretch_done, eye_rest_done, walk_done,
                challenge_completed, completed)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                brk.session_id,
                brk.break_type,
                brk.duration_minutes,
                brk.started_at,
                brk.ended_at,
                int(brk.squats_done),
                int(brk.water_done),
                int(brk.stretch_done),
                int(brk.eye_rest_done),
                int(brk.walk_done),
                brk.challenge_completed,
                int(brk.completed),
            ),
        )
        return cur.lastrowid  # type: ignore[return-value]

    def complete_break(self, break_id: int, brk: BreakRecord) -> None:
        self._execute(
            """UPDATE breaks
               SET ended_at=?, squats_done=?, water_done=?, stretch_done=?,
                   eye_rest_done=?, walk_done=?, challenge_completed=?, completed=1
               WHERE id=?""",
            (
                brk.ended_at,
                int(brk.squats_done),
                int(brk.water_done),
                int(brk.stretch_done),
                int(brk.eye_rest_done),
                int(brk.walk_done),
                brk.challenge_completed,
                break_id,
            ),
        )

    def count_completed_breaks_today(self) -> int:
        return self._fetch_value(
            "SELECT COUNT(*) FROM breaks WHERE DATE(started_at)=? AND completed=1",
            (today_str(),),
            default=0,
        )

    def count_full_checklist_breaks(self) -> int:
        return self._fetch_value(
            "SELECT COUNT(*) FROM breaks WHERE completed=1 AND squats_done=1 AND water_done=1 AND stretch_done=1 AND eye_rest_done=1",
            default=0,
        )

    def update_break_checklist(self, break_id: int, results: dict) -> None:
        """Update a break record with checklist results from the dialog."""
        self._execute(
            """UPDATE breaks
               SET squats_done=?, water_done=?, stretch_done=?,
                   eye_rest_done=?, walk_done=?, challenge_completed=?, completed=1
               WHERE id=?""",
            (
                results.get("squats_done", 0),
                results.get("water_done", 0),
                results.get("stretch_done", 0),
                results.get("eye_rest_done", 0),
                results.get("walk_done", 0),
                results.get("challenge_completed", ""),
                break_id,
            ),
        )
