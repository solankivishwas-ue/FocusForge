"""FocusForge — Root window with sidebar navigation and screen management."""

from __future__ import annotations

import logging
import customtkinter as ctk

from src.ui.theme import Theme

logger = logging.getLogger("focusforge.ui")


class MainWindow(ctk.CTk):
    """Root application window with animated sidebar and content area."""

    NAV_ITEMS: list[tuple[str, str, str]] = [
        ("timer",        "⏱",  "Timer"),
        ("dashboard",    "📊", "Dashboard"),
        ("analytics",    "📈", "Analytics"),
        ("achievements", "🏆", "Achievements"),
        ("export",       "📤", "Export"),
        ("settings",     "⚙️",  "Settings"),
    ]

    def __init__(self, app) -> None:
        super().__init__()
        self._app = app
        self._screens: dict[str, ctk.CTkFrame] = {}
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._current_screen: str = ""

        # Window config
        self.title("FocusForge — Productivity Coach")
        self.geometry("1020x720")
        self.minsize(860, 600)
        self.configure(fg_color=Theme.BG_DARKEST)

        Theme.configure_ctk()

        # Handle close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_layout()

    # ── Layout ──────────────────────────────────────────────────────────

    def _build_layout(self) -> None:
        # Main container
        self._root_frame = ctk.CTkFrame(self, fg_color=Theme.BG_DARKEST)
        self._root_frame.pack(fill="both", expand=True)

        # Sidebar
        self._sidebar = ctk.CTkFrame(
            self._root_frame, fg_color=Theme.BG_DARK,
            width=220, corner_radius=0,
        )
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)

        # Logo / brand
        logo_frame = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(20, 8))

        ctk.CTkLabel(
            logo_frame, text="🔥", font=(Theme.FF, 28),
        ).pack(side="left")

        ctk.CTkLabel(
            logo_frame, text="FocusForge", font=(Theme.FF, 20, "bold"),
            text_color=Theme.PRIMARY_LIGHT,
        ).pack(side="left", padx=(8, 0))

        # Version badge
        ctk.CTkLabel(
            self._sidebar, text="v1.0.0", font=Theme.FONT_TINY,
            text_color=Theme.TEXT_MUTED,
        ).pack(padx=16, anchor="w", pady=(0, 16))

        # Divider
        ctk.CTkFrame(self._sidebar, fg_color=Theme.BORDER, height=1).pack(fill="x", padx=16)

        # Nav buttons
        nav_container = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        nav_container.pack(fill="x", padx=12, pady=12)

        for key, icon, label in self.NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_container,
                text=f"  {icon}   {label}",
                anchor="w",
                font=Theme.FONT_BODY,
                fg_color="transparent",
                hover_color=Theme.BG_HOVER,
                text_color=Theme.TEXT_SECONDARY,
                height=40,
                corner_radius=Theme.RADIUS_SM,
                command=lambda k=key: self.show_screen(k),
            )
            btn.pack(fill="x", pady=2)
            self._nav_buttons[key] = btn

        # Bottom spacer
        ctk.CTkFrame(self._sidebar, fg_color="transparent").pack(fill="both", expand=True)

        # Bottom info
        self._bottom_info = ctk.CTkLabel(
            self._sidebar, text="", font=Theme.FONT_TINY,
            text_color=Theme.TEXT_MUTED, wraplength=190, justify="left",
        )
        self._bottom_info.pack(padx=16, pady=(0, 16), anchor="w")

        # Content area
        self._content = ctk.CTkFrame(
            self._root_frame, fg_color=Theme.BG_DARK,
            corner_radius=0,
        )
        self._content.pack(side="left", fill="both", expand=True)

    # ── Screen management ────────────────────────────────────────────────

    def register_screen(self, key: str, screen: ctk.CTkFrame) -> None:
        self._screens[key] = screen
        screen.place(relx=0, rely=0, relwidth=1, relheight=1)
        screen.place_forget()

    def show_screen(self, key: str) -> None:
        if key == self._current_screen:
            return

        # Hide current
        if self._current_screen and self._current_screen in self._screens:
            self._screens[self._current_screen].place_forget()

        # Update nav button styles
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(
                    fg_color=Theme.PRIMARY_DARK,
                    text_color=Theme.TEXT_PRIMARY,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=Theme.TEXT_SECONDARY,
                )

        # Show new
        if key in self._screens:
            screen = self._screens[key]
            screen.place(relx=0, rely=0, relwidth=1, relheight=1)

            # Refresh the screen data
            if hasattr(screen, "refresh"):
                try:
                    screen.refresh()
                except Exception:
                    logger.exception("Error refreshing screen %s", key)

        self._current_screen = key
        logger.debug("Switched to screen: %s", key)

    def get_content_parent(self) -> ctk.CTkFrame:
        return self._content

    def update_bottom_info(self, text: str) -> None:
        self._bottom_info.configure(text=text)

    # ── Close handling ───────────────────────────────────────────────────

    def _on_close(self) -> None:
        try:
            self._app.on_shutdown()
        except Exception:
            logger.exception("Error during shutdown")
        self.destroy()
