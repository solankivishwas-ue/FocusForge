"""FocusForge — Entry point.

Usage:
    python main.py
"""

from __future__ import annotations

import sys
import os

# Ensure project root is on sys.path for imports
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.utils.helpers import ensure_directories, get_db_path, get_log_dir
from src.utils.logger import setup_logging


def main() -> None:
    # 1. Create directories
    ensure_directories()

    # 2. Setup logging
    logger = setup_logging(get_log_dir())
    logger.info("=" * 60)
    logger.info("FocusForge starting...")

    # 3. Create and run app
    try:
        from src.app import App

        db_path = get_db_path()
        app = App(db_path)
        app.run()
    except Exception:
        logger.exception("Fatal error in FocusForge")
        raise


if __name__ == "__main__":
    main()
