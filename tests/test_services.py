"""FocusForge — Basic service unit tests."""

from __future__ import annotations

import sys
import os
import unittest

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestScoreService(unittest.TestCase):
    """Test Focus Score calculation logic."""

    def test_score_label_elite(self):
        from src.services.score_service import ScoreService
        label, colour = ScoreService.get_label_for_score(95)
        self.assertEqual(label, "Elite")
        self.assertEqual(colour, "#10b981")

    def test_score_label_excellent(self):
        from src.services.score_service import ScoreService
        label, _ = ScoreService.get_label_for_score(85)
        self.assertEqual(label, "Excellent")

    def test_score_label_good(self):
        from src.services.score_service import ScoreService
        label, _ = ScoreService.get_label_for_score(75)
        self.assertEqual(label, "Good")

    def test_score_label_average(self):
        from src.services.score_service import ScoreService
        label, _ = ScoreService.get_label_for_score(65)
        self.assertEqual(label, "Average")

    def test_score_label_needs_improvement(self):
        from src.services.score_service import ScoreService
        label, _ = ScoreService.get_label_for_score(50)
        self.assertEqual(label, "Needs Improvement")

    def test_score_label_zero(self):
        from src.services.score_service import ScoreService
        label, _ = ScoreService.get_label_for_score(0)
        self.assertEqual(label, "Needs Improvement")


class TestHealthService(unittest.TestCase):
    """Test health/wellness service."""

    def test_checklist_has_items(self):
        from src.services.health_service import HealthService
        hs = HealthService()
        checklist = hs.get_break_checklist()
        self.assertTrue(len(checklist) >= 5)

    def test_challenge_generation(self):
        from src.services.health_service import HealthService
        hs = HealthService()
        challenge = hs.get_random_challenge(0)
        self.assertIsInstance(challenge, str)
        self.assertTrue(len(challenge) > 5)

    def test_challenge_scaling(self):
        from src.services.health_service import HealthService
        hs = HealthService()
        # At 0 sessions, only min_sessions=0 challenges are available
        for _ in range(20):
            challenge = hs.get_random_challenge(0)
            self.assertIsInstance(challenge, str)

    def test_squat_count_extraction(self):
        from src.services.health_service import HealthService
        count = HealthService.get_squats_count_for_challenge("Do 15 squats")
        self.assertEqual(count, 15)

    def test_squat_count_no_squats(self):
        from src.services.health_service import HealthService
        count = HealthService.get_squats_count_for_challenge("20 jumping jacks")
        self.assertEqual(count, 0)


class TestMotivationService(unittest.TestCase):
    """Test motivational message generation."""

    def test_general_messages_exist(self):
        from src.services.motivation_service import MotivationService
        self.assertTrue(len(MotivationService.GENERAL) >= 30)

    def test_start_messages_all_categories(self):
        from src.services.motivation_service import MotivationService
        from src.utils.constants import CATEGORIES
        for cat in CATEGORIES:
            self.assertIn(cat, MotivationService.START_MESSAGES)

    def test_session_complete_messages(self):
        from src.services.motivation_service import MotivationService
        self.assertTrue(len(MotivationService.SESSION_COMPLETE) >= 5)


class TestHelpers(unittest.TestCase):
    """Test utility helpers."""

    def test_format_time_minutes(self):
        from src.utils.helpers import format_time
        self.assertEqual(format_time(90), "01:30")

    def test_format_time_hours(self):
        from src.utils.helpers import format_time
        self.assertEqual(format_time(3661), "1:01:01")

    def test_format_time_zero(self):
        from src.utils.helpers import format_time
        self.assertEqual(format_time(0), "00:00")

    def test_format_time_negative(self):
        from src.utils.helpers import format_time
        self.assertEqual(format_time(-10), "00:00")

    def test_format_duration_hours_short(self):
        from src.utils.helpers import format_duration_hours
        self.assertEqual(format_duration_hours(1800), "30m")

    def test_format_duration_hours_long(self):
        from src.utils.helpers import format_duration_hours
        self.assertEqual(format_duration_hours(5400), "1h 30m")

    def test_format_duration_hours_exact(self):
        from src.utils.helpers import format_duration_hours
        self.assertEqual(format_duration_hours(7200), "2h")

    def test_today_str_format(self):
        from src.utils.helpers import today_str
        result = today_str()
        self.assertEqual(len(result), 10)  # YYYY-MM-DD
        self.assertEqual(result[4], "-")

    def test_now_str_format(self):
        from src.utils.helpers import now_str
        result = now_str()
        self.assertIn("T", result)


class TestEnums(unittest.TestCase):
    """Test model enums."""

    def test_session_states(self):
        from src.models.enums import SessionState
        states = [SessionState.IDLE, SessionState.FOCUSING,
                  SessionState.ON_BREAK, SessionState.ON_LONG_BREAK,
                  SessionState.PAUSED]
        self.assertEqual(len(states), 5)

    def test_break_types(self):
        from src.models.enums import BreakType
        self.assertEqual(BreakType.SHORT.value, "short")
        self.assertEqual(BreakType.LONG.value, "long")


class TestConstants(unittest.TestCase):
    """Test application constants."""

    def test_categories_count(self):
        from src.utils.constants import CATEGORIES
        self.assertEqual(len(CATEGORIES), 17)

    def test_xp_values_positive(self):
        from src.utils.constants import (
            XP_FOCUS_SESSION, XP_BREAK_COMPLETE,
            XP_STREAK_BONUS, XP_DAILY_GOAL, XP_WEEKLY_GOAL,
        )
        for xp in [XP_FOCUS_SESSION, XP_BREAK_COMPLETE,
                    XP_STREAK_BONUS, XP_DAILY_GOAL, XP_WEEKLY_GOAL]:
            self.assertGreater(xp, 0)


if __name__ == "__main__":
    unittest.main()
