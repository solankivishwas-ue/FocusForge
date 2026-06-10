"""FocusForge — Enumerations."""

from __future__ import annotations

from enum import Enum, auto


class SessionState(Enum):
    IDLE = auto()
    FOCUSING = auto()
    ON_BREAK = auto()
    ON_LONG_BREAK = auto()
    PAUSED = auto()


class BreakType(Enum):
    SHORT = "short"
    LONG = "long"


class Category(Enum):
    PYTHON = "Python"
    DJANGO = "Django"
    FASTAPI = "FastAPI"
    FLASK = "Flask"
    POSTGRESQL = "PostgreSQL"
    MYSQL = "MySQL"
    AWS = "AWS"
    SYSTEM_DESIGN = "System Design"
    DSA = "DSA"
    INTERVIEW_PREP = "Interview Preparation"
    JOB_APPLICATIONS = "Job Applications"
    RESUME = "Resume Improvement"
    LINKEDIN = "LinkedIn Networking"
    PORTFOLIO = "Portfolio Project"
    OPEN_SOURCE = "Open Source Contribution"
    LEARNING = "Learning/Research"
    OTHER = "Other"
