"""
/****************************************************************
 Class BasePage  (ABSTRACT superclass of every screen)
 Implemented by: All members (shared UI)
 Purpose : Common look and helpers for all pages. Each page MUST
           override build() and may override refresh()
           (inheritance + polymorphism in the user interface).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk
from abc import ABC, abstractmethod

from youthvital.gui import widgets
from youthvital.gui.theme import COLORS, font


class BasePage(tk.Frame, ABC):
    PAGE_TITLE = "YouthVital"

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self._app = app            # the controller (YouthVitalApp)
        self.build()
        self.refresh()

    @abstractmethod
    def build(self):
        """Create the widgets of this page."""

    def refresh(self):
        """Reload data shown on the page (overridden by data pages)."""

    # ---------------------------------------------------------------- shared helpers
    def make_header(self, title, subtitle="", back_to=None, accent=None, right_button=None):
        bar = tk.Frame(self, bg=COLORS["bg"])
        bar.pack(fill="x", padx=18, pady=(16, 6))
        if back_to:
            back = tk.Canvas(bar, width=38, height=38, bg=COLORS["bg"], highlightthickness=0, cursor="hand2")
            back.create_oval(2, 2, 36, 36, outline=COLORS["line"], width=2, fill=COLORS["card"])
            back.create_text(19, 18, text="‹", font=font(18, "bold"), fill=COLORS["text"])
            back.bind("<Button-1>", lambda e: self._app.show_page(back_to))
            back.pack(side="left", padx=(0, 10))
        text = tk.Frame(bar, bg=COLORS["bg"])
        text.pack(side="left", fill="x", expand=True)
        tk.Label(text, text=title, bg=COLORS["bg"], fg=accent or COLORS["text"],
                 font=font(17, "bold"), anchor="w").pack(fill="x")
        if subtitle:
            tk.Label(text, text=subtitle, bg=COLORS["bg"], fg=COLORS["muted"], font=font(9),
                     anchor="w").pack(fill="x")
        if right_button:
            label, command = right_button
            widgets.RoundedButton(bar, label, command, bg=COLORS["card"], fg=COLORS["text"],
                                  hover=COLORS["line"], width=86, height=34, font_size=9).pack(side="right")
        return bar

    def section_title(self, parent, text, sub=""):
        tk.Label(parent, text=text, bg=parent.cget("bg"), fg=COLORS["text"], font=font(12, "bold"),
                 anchor="w").pack(fill="x")
        if sub:
            tk.Label(parent, text=sub, bg=parent.cget("bg"), fg=COLORS["muted"], font=font(9),
                     anchor="w", justify="left", wraplength=360).pack(fill="x", pady=(0, 8))

    def warn(self, message, title="Wrong user input"):
        widgets.show_warning(self, title, message)

    def info(self, message, title="Done"):
        widgets.show_info(self, title, message)

    def confirm(self, message, title="Please confirm"):
        return widgets.ask_yes_no(self, title, message)
