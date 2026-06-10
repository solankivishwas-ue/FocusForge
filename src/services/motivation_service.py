"""FocusForge — Smart motivational message engine."""

from __future__ import annotations

import random
from datetime import datetime


class MotivationService:
    """Context-aware motivational messages for backend developers."""

    def __init__(self, stats_repo, session_repo, settings_repo) -> None:
        self._stats = stats_repo
        self._sess = session_repo
        self._settings = settings_repo

    # ── Message banks ────────────────────────────────────────────────────

    GENERAL = [
        "Every line of code is a step toward your dream job. Keep typing.",
        "Senior devs weren't born senior. They just never stopped learning.",
        "You're not just coding — you're building your future career.",
        "The best backend engineers are made in sessions like this one.",
        "Consistency beats talent. Show up, write code, repeat.",
        "Your future self will thank you for this session.",
        "Django, FastAPI, Flask — you're mastering them all. One session at a time.",
        "Think of this as compound interest for your career.",
        "The developer who practices daily outperforms the one who crams.",
        "REST APIs don't build themselves. But you do. Keep going.",
        "Every system design you study now is an interview you'll ace later.",
        "PostgreSQL queries don't optimize themselves — that's why companies need YOU.",
        "Debugging is just detective work. You're Sherlock with a keyboard.",
        "The cloud isn't scary. You've got this. One AWS service at a time.",
        "Coffee's brewing, code's flowing — this is where legends are made.",
        "Imposter syndrome is proof you're pushing your boundaries.",
        "You're not stuck. You're just loading the next level.",
        "The only bad coding session is the one you didn't start.",
        "Today's struggle is tomorrow's stack overflow answer.",
        "You're literally becoming a better engineer right now.",
        "Focus is your superpower. Distractions fear you.",
        "This commit could be the one that changes everything.",
        "Backend mastery isn't a destination — it's this exact moment.",
        "You chose the hard path. That's what makes you exceptional.",
        "While others scroll, you build. That's the difference.",
        "Algorithms and data structures are your secret weapons.",
        "Every API endpoint you design makes you more valuable.",
        "Git commit your progress. You've earned it.",
        "Microservices, monoliths — you'll architect them all.",
        "The best time to start was yesterday. The next best time is now.",
        "You're not preparing for interviews — you're preparing for a career.",
        "One more function, one more test, one more step closer.",
        "Your portfolio project will impress. Keep building.",
        "SQL joins in your sleep — that's the goal. You're getting there.",
        "FastAPI's speed has nothing on your learning velocity.",
        "Docker, Kubernetes, CI/CD — the stack is within reach.",
        "Think of bugs as puzzles. You love puzzles.",
        "Your LinkedIn will tell a story of dedication. Keep writing it.",
        "Open source contributions show the world your skills.",
        "The keyboard is mightier than the résumé. But write both.",
    ]

    STREAK_MESSAGES = [
        "🔥 Your {streak}-day streak is on fire! Don't let it die!",
        "💪 {streak} days straight! Discipline IS freedom.",
        "⚡ {streak}-day streak! You're becoming unstoppable.",
        "🏆 {streak} days of consistency. Most devs can't do this.",
        "🌟 {streak} consecutive days! You're in the top 1%.",
        "🚀 {streak} days! This streak is your greatest asset.",
    ]

    GOAL_CLOSE = [
        "Almost there! Just {remaining} more to hit your daily goal.",
        "One more session and you'll smash your daily target!",
        "You're {pct}% of the way to today's goal. Finish strong!",
        "So close to your goal — don't stop now!",
        "Your daily goal is within reach. Push through!",
    ]

    SESSION_COMPLETE = [
        "Session #{count} done! You're on a roll. 🎉",
        "Another one down. {count} sessions today — impressive!",
        "Boom! #{count} complete. Your brain is growing stronger.",
        "Session #{count} logged. Consistency is everything.",
        "✅ #{count} finished! Take a well-deserved break.",
        "That's {count} sessions today! You're a machine.",
        "#{count} in the books. The grind never lies.",
    ]

    BREAK_MESSAGES = [
        "Your brain needs this reset. Come back sharper! 🧠",
        "Stretch, hydrate, move. Your body carries your brain.",
        "A rested developer is a productive developer.",
        "Even GPUs need cooling. You do too.",
        "Step away. The code will still be there. You'll see it differently.",
        "Breaks aren't weakness — they're strategy.",
        "Quick reset, then back to greatness.",
    ]

    START_MESSAGES = {
        "Python":                "Let's write some Pythonic code! 🐍",
        "Django":                "Time to build something with Django! 🎸",
        "FastAPI":               "FastAPI time — let's go fast! ⚡",
        "Flask":                 "Lightweight and powerful — Flask mode activated.",
        "PostgreSQL":            "Let's master those PostgreSQL queries! 🐘",
        "MySQL":                 "MySQL time — relational mastery awaits.",
        "AWS":                   "Cloud engineering session — AWS incoming! ☁️",
        "System Design":         "Thinking at scale. System design mode. 🏗️",
        "DSA":                   "Algorithms & DS — sharpen that edge! 🗡️",
        "Interview Preparation": "Interview prep — future you says thanks! 🎯",
        "Job Applications":      "Sending applications — opportunity awaits! 📮",
        "Resume Improvement":    "Polishing the resume — make it shine! ✨",
        "LinkedIn Networking":   "Networking matters. Let's connect! 🤝",
        "Portfolio Project":     "Building the portfolio — show them what you've got! 🚀",
        "Open Source Contribution": "Open source time — give back and grow! 🌍",
        "Learning/Research":     "Learning mode — knowledge is power! 📚",
        "Other":                 "Let's make this session count! 💪",
    }

    # ── Public API ───────────────────────────────────────────────────────

    def get_contextual_message(self) -> str:
        profile = self._stats.get_user_profile()
        sessions_today = self._sess.count_completed_today()
        goals = self._settings.get_goal_settings()
        daily_target = int(goals.get("daily_sessions", 5))

        # Priority: close to goal > streak > general
        remaining = max(0, daily_target - sessions_today)
        if 0 < remaining <= 2:
            msg = random.choice(self.GOAL_CLOSE)
            pct = int((sessions_today / daily_target) * 100) if daily_target else 0
            return msg.format(remaining=remaining, pct=pct)

        streak = profile.current_streak_days
        if streak >= 3 and random.random() < 0.4:
            return random.choice(self.STREAK_MESSAGES).format(streak=streak)

        return random.choice(self.GENERAL)

    def get_session_start_message(self, category: str) -> str:
        return self.START_MESSAGES.get(category, random.choice(self.GENERAL))

    def get_session_complete_message(self, sessions_today: int) -> str:
        return random.choice(self.SESSION_COMPLETE).format(count=sessions_today)

    def get_break_message(self) -> str:
        return random.choice(self.BREAK_MESSAGES)

    def get_streak_message(self, streak: int) -> str:
        if streak < 1:
            return "Start your streak today!"
        return random.choice(self.STREAK_MESSAGES).format(streak=streak)
