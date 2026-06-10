"""FocusForge — Dark-theme design system."""

from __future__ import annotations

import customtkinter as ctk


class Theme:
    """Centralised colour palette, fonts, spacing tokens."""

    # ── Backgrounds ──────────────────────────────────────────────────────
    BG_DARKEST  = "#0a0a12"
    BG_DARK     = "#0f0f1a"
    BG_CARD     = "#1a1a2e"
    BG_HOVER    = "#252540"
    BG_INPUT    = "#16162a"

    # ── Primary ──────────────────────────────────────────────────────────
    PRIMARY       = "#7c3aed"
    PRIMARY_LIGHT = "#a78bfa"
    PRIMARY_DARK  = "#5b21b6"

    # ── Accents ──────────────────────────────────────────────────────────
    CYAN   = "#06b6d4"
    GREEN  = "#10b981"
    AMBER  = "#f59e0b"
    RED    = "#ef4444"
    PINK   = "#ec4899"
    BLUE   = "#3b82f6"

    # ── Text ─────────────────────────────────────────────────────────────
    TEXT_PRIMARY   = "#e2e8f0"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED     = "#64748b"

    # ── Borders ──────────────────────────────────────────────────────────
    BORDER       = "#2a2a3e"
    BORDER_LIGHT = "#3a3a50"

    # ── Fonts ────────────────────────────────────────────────────────────
    FF = "Segoe UI"
    FONT_TIMER_XL  = (FF, 56, "bold")
    FONT_TIMER     = (FF, 42, "bold")
    FONT_HEADING_LG = (FF, 26, "bold")
    FONT_HEADING   = (FF, 20, "bold")
    FONT_SUBHEADING = (FF, 16, "bold")
    FONT_BODY_BOLD = (FF, 14, "bold")
    FONT_BODY      = (FF, 14)
    FONT_SMALL     = (FF, 12)
    FONT_TINY      = (FF, 10)

    # ── Spacing ──────────────────────────────────────────────────────────
    PAD_SM = 8
    PAD_MD = 16
    PAD_LG = 24
    PAD_XL = 32

    RADIUS_SM = 6
    RADIUS_MD = 10
    RADIUS_LG = 16

    # ── Category colours ─────────────────────────────────────────────────
    CATEGORY_COLORS: dict[str, str] = {
        "Python":                "#3b82f6",
        "Django":                "#059669",
        "FastAPI":               "#10b981",
        "Flask":                 "#6b7280",
        "PostgreSQL":            "#3b82f6",
        "MySQL":                 "#f97316",
        "AWS":                   "#f59e0b",
        "System Design":         "#8b5cf6",
        "DSA":                   "#ef4444",
        "Interview Preparation": "#ec4899",
        "Job Applications":      "#06b6d4",
        "Resume Improvement":    "#14b8a6",
        "LinkedIn Networking":   "#3b82f6",
        "Portfolio Project":     "#a855f7",
        "Open Source Contribution": "#22c55e",
        "Learning/Research":     "#eab308",
        "Other":                 "#64748b",
    }

    @staticmethod
    def configure_ctk() -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
