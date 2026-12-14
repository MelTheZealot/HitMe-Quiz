"""Dark-mode theme constants and cross-platform font helpers for Tkinter."""

import platform
import tkinter as tk


class Theme:
    """Dark mode color palette and typography."""

    BG_DARK = "#12151c"
    BG_SIDEBAR = "#171b24"
    BG_CARD = "#1d222e"
    BG_ELEVATED = "#252c3b"
    BG_INPUT = "#151922"

    BORDER = "#2e3648"
    TEXT_PRIMARY = "#eef2f7"
    TEXT_SECONDARY = "#b0bac9"
    TEXT_MUTED = "#7d8899"

    ACCENT = "#4f8cff"
    ACCENT_HOVER = "#6aa0ff"
    SUCCESS = "#2ecc71"
    SUCCESS_BG = "#193829"
    WARNING = "#f39c12"
    WARNING_BG = "#3a2c14"
    DANGER = "#e74c3c"
    DANGER_BG = "#3b1b1c"

    @staticmethod
    def font_family() -> str:
        sys_name = platform.system()
        if sys_name == "Windows":
            return "Segoe UI"
        if sys_name == "Darwin":
            return "Helvetica Neue"
        return "DejaVu Sans"

    @classmethod
    def font(cls, size: int = 11, bold: bool = False) -> tuple:
        weight = "bold" if bold else "normal"
        return (cls.font_family(), size, weight)

    @classmethod
    def mono_font(cls, size: int = 10) -> tuple:
        sys_name = platform.system()
        family = "Consolas" if sys_name == "Windows" else "DejaVu Sans Mono"
        return (family, size)


def make_button(
    parent: tk.Widget,
    text: str,
    command,
    bg: str = Theme.BG_ELEVATED,
    fg: str = Theme.TEXT_PRIMARY,
    active_bg: str = Theme.ACCENT,
    font_size: int = 10,
    bold: bool = True,
    padx: int = 14,
    pady: int = 8,
    width: int | None = None,
) -> tk.Button:
    """Create a cleanly styled flat dark-mode Tkinter button."""
    kwargs = {
        "text": text,
        "command": command,
        "bg": bg,
        "fg": fg,
        "activebackground": active_bg,
        "activeforeground": Theme.TEXT_PRIMARY,
        "relief": tk.FLAT,
        "bd": 0,
        "highlightthickness": 1,
        "highlightbackground": Theme.BORDER,
        "font": Theme.font(font_size, bold=bold),
        "padx": padx,
        "pady": pady,
        "cursor": "hand2",
    }
    if width is not None:
        kwargs["width"] = width
    return tk.Button(parent, **kwargs)
