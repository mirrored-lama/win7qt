import os
import sys

# Must run BEFORE PySide6 / QApplication is created
if sys.platform == "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "windows:dpiawareness=1")

from .dialogs import Win7Dialog, ask_text, confirm, error, info, warning
from .theme import (
    Win7Style,
    apply_win7_theme,
    get_title_font,
    make_win7_icon,
    make_win7_palette,
)
from .window import Win7TitleBar, Win7Window, draw_win7_frame, run, wrap

__all__ = [
    "Win7Dialog",
    "Win7Style",
    "Win7TitleBar",
    "Win7Window",
    "apply_win7_theme",
    "ask_text",
    "confirm",
    "draw_win7_frame",
    "error",
    "get_title_font",
    "info",
    "make_win7_icon",
    "make_win7_palette",
    "run",
    "warning",
    "wrap",
]