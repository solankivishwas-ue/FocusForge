"""FocusForge — Health / wellness service."""

from __future__ import annotations

import random
import re


class HealthService:
    """Break checklists and random wellness challenges."""

    BREAK_CHECKLIST: list[tuple[str, str, str]] = [
        ("squats",           "🏋️ Do 10 squats",                    "squats_done"),
        ("water",            "💧 Drink a glass of water",           "water_done"),
        ("neck_stretch",     "🧘 Stretch your neck (30s each side)","stretch_done"),
        ("shoulder_stretch", "💆 Roll shoulders 15× each way",     "stretch_done"),
        ("stand_walk",       "🚶 Stand up and walk for 1 minute",  "walk_done"),
        ("eye_rest",         "👀 20-20-20: Look 20ft away, 20s",   "eye_rest_done"),
    ]

    CHALLENGES: list[tuple[str, int]] = [
        ("Do 10 squats",                           0),
        ("Do 15 squats",                           3),
        ("Do 20 squats",                           6),
        ("Do 25 squats",                           9),
        ("20 jumping jacks",                       2),
        ("30 jumping jacks",                       5),
        ("2-minute walk around the room",          0),
        ("60-second wall sit",                     4),
        ("90-second wall sit",                     8),
        ("10 push-ups",                            5),
        ("15 push-ups",                            8),
        ("Deep breathing: 4-7-8 pattern ×5",       0),
        ("Box breathing: 4-4-4-4 pattern ×6",      2),
        ("30-second plank",                        3),
        ("45-second plank",                        6),
        ("60-second plank",                        9),
        ("Arm circles: 20 each direction",         1),
        ("Calf raises: 20 reps",                   1),
        ("Calf raises: 30 reps",                   5),
        ("Touch your toes and hold 15s",           0),
        ("Wrist & finger stretches: 30s each",     0),
        ("Shoulder rolls: 15 each direction",      0),
        ("15 lunges (alternating)",                7),
        ("10 burpees",                            10),
        ("High knees: 30 seconds",                 4),
        ("Mountain climbers: 20 reps",             6),
    ]

    def get_break_checklist(self) -> list[tuple[str, str, str]]:
        return list(self.BREAK_CHECKLIST)

    def get_random_challenge(self, sessions_completed: int) -> str:
        eligible = [c for c, min_s in self.CHALLENGES if sessions_completed >= min_s]
        if not eligible:
            eligible = [self.CHALLENGES[0][0]]
        return random.choice(eligible)

    @staticmethod
    def get_squats_count_for_challenge(challenge: str) -> int:
        m = re.search(r"(\d+)\s*squats", challenge, re.IGNORECASE)
        return int(m.group(1)) if m else 0
