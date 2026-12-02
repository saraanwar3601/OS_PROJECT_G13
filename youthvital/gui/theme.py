"""
theme.py - colours and fonts shared by every page (one place = consistent UI).

AI Usage: Generated with Claude (Anthropic); reviewed by the group.
"""
import tkinter.font as tkfont

COLORS = {
    "bg": "#F6F4FA",
    "card": "#FFFFFF",
    "text": "#1E1B2E",
    "muted": "#7A7690",
    "line": "#E6E2F0",
    "dark": "#1E1B2E",
    "primary": "#6C5CE7",
    "primary_light": "#ECE9FF",
    "danger": "#E5484D",
    "danger_light": "#FDE8E8",
    "success": "#2FB383",
    "warning": "#F5A524",
    "white": "#FFFFFF",
    "ring_bg": "#EDEAF5",
}

# Each module has a main colour and a light pastel background.
MODULE_COLORS = {
    "food": {"main": "#FF8A4C", "light": "#FFEBDD"},
    "sleep": {"main": "#7C6CF0", "light": "#ECE8FF"},
    "movement": {"main": "#22B07D", "light": "#DDF5EC"},
    "social": {"main": "#EC5C9A", "light": "#FFE3EF"},
}

_FONT_FAMILY = None


def font_family():
    """Pick a nice font that exists on this computer (Windows / Mac / Linux)."""
    global _FONT_FAMILY
    if _FONT_FAMILY is None:
        available = set(tkfont.families())
        for name in ("Segoe UI", "SF Pro Display", "Helvetica Neue", "Poppins", "DejaVu Sans", "Arial"):
            if name in available:
                _FONT_FAMILY = name
                break
        else:
            _FONT_FAMILY = "TkDefaultFont"
    return _FONT_FAMILY


def font(size=11, weight="normal"):
    return (font_family(), size, weight)
