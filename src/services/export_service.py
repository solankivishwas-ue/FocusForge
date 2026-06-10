"""FocusForge — Data export service (CSV, Excel, JSON)."""

from __future__ import annotations

import csv
import json
import logging
from pathlib import Path

from src.utils.helpers import today_str, days_ago_str, format_duration_hours

logger = logging.getLogger("focusforge.export")


class ExportService:
    """Export session history, category reports, and full productivity reports."""

    def __init__(self, session_repo, stats_repo) -> None:
        self._sess = session_repo
        self._stats = stats_repo

    # ── Sessions ─────────────────────────────────────────────────────────

    def _get_sessions_data(self, start: str | None, end: str | None) -> list[dict]:
        if start and end:
            sessions = self._sess.get_sessions_in_range(start, end)
        else:
            sessions = self._sess.get_all_sessions(limit=5000)
        return [s.to_dict() for s in sessions]

    def export_sessions_csv(self, filepath: str, start: str | None = None, end: str | None = None) -> None:
        data = self._get_sessions_data(start, end)
        if not data:
            data = [{"info": "No sessions found"}]
        path = Path(filepath)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        logger.info("Exported %d sessions to %s", len(data), path)

    def export_sessions_excel(self, filepath: str, start: str | None = None, end: str | None = None) -> None:
        data = self._get_sessions_data(start, end)
        try:
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Sessions"
            if data:
                ws.append(list(data[0].keys()))
                for row in data:
                    ws.append(list(row.values()))
            wb.save(filepath)
            logger.info("Exported %d sessions to Excel: %s", len(data), filepath)
        except ImportError:
            logger.warning("openpyxl not available, falling back to CSV")
            self.export_sessions_csv(filepath.replace(".xlsx", ".csv"), start, end)

    def export_sessions_json(self, filepath: str, start: str | None = None, end: str | None = None) -> None:
        data = self._get_sessions_data(start, end)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info("Exported %d sessions to JSON: %s", len(data), filepath)

    # ── Category reports ─────────────────────────────────────────────────

    def _get_category_data(self, days: int) -> list[dict]:
        start = days_ago_str(days)
        end = today_str()
        breakdown = self._sess.get_category_breakdown(start, end)
        return [
            {"category": cat, "seconds": secs, "hours": format_duration_hours(secs)}
            for cat, secs in breakdown.items()
        ]

    def export_category_report_csv(self, filepath: str, days: int = 30) -> None:
        data = self._get_category_data(days)
        if not data:
            data = [{"category": "No data", "seconds": 0, "hours": "0m"}]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["category", "seconds", "hours"])
            writer.writeheader()
            writer.writerows(data)
        logger.info("Category report exported to %s", filepath)

    def export_category_report_excel(self, filepath: str, days: int = 30) -> None:
        data = self._get_category_data(days)
        try:
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Category Report"
            ws.append(["Category", "Total Seconds", "Duration"])
            for row in data:
                ws.append([row["category"], row["seconds"], row["hours"]])
            wb.save(filepath)
        except ImportError:
            self.export_category_report_csv(filepath.replace(".xlsx", ".csv"), days)

    # ── Full report ──────────────────────────────────────────────────────

    def export_productivity_report_json(self, filepath: str) -> None:
        profile = self._stats.get_user_profile()
        lifetime = self._stats.get_lifetime_stats()
        categories = self._get_category_data(365)
        report = {
            "generated_at": today_str(),
            "profile": {
                "level": profile.current_level,
                "total_xp": profile.total_xp,
                "current_streak": profile.current_streak_days,
                "longest_streak": profile.longest_streak_days,
                "lifetime_focus_hours": round(profile.lifetime_focus_seconds / 3600, 1),
            },
            "lifetime_stats": lifetime,
            "category_breakdown_yearly": categories,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        logger.info("Full productivity report exported to %s", filepath)
