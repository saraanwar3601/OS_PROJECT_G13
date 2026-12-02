"""
widgets.py - reusable custom widgets (rounded cards, pill buttons,
progress rings, scrollable page, styled pop-up dialogs, small icons).

Every page re-uses these, so the whole app looks the same
(UI consistency rule) and no page repeats drawing code (cohesion).

AI Usage: Generated with Claude (Anthropic); reviewed by the group.
"""
import tkinter as tk
from tkinter import ttk

from youthvital.gui.theme import COLORS, font

ACTIVE_DIALOG = None     # the dialog currently open (used by the screenshot tool)


# ----------------------------------------------------------------- drawing helpers
def round_rect(canvas, x1, y1, x2, y2, r=16, **kwargs):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def draw_icon(canvas, key, cx, cy, size, color, bg):
    """Tiny vector icons so we do not need image files or emoji fonts."""
    s = size / 2
    if key == "food":          # apple
        canvas.create_oval(cx - s * .8, cy - s * .6, cx + s * .8, cy + s * .9, fill=color, outline="")
        canvas.create_line(cx, cy - s * .55, cx + s * .15, cy - s * .95, fill=COLORS["text"], width=2)
        canvas.create_oval(cx + s * .15, cy - s * 1.0, cx + s * .6, cy - s * .7, fill=COLORS["success"], outline="")
    elif key == "sleep":       # moon
        canvas.create_oval(cx - s * .85, cy - s * .85, cx + s * .85, cy + s * .85, fill=color, outline="")
        canvas.create_oval(cx - s * .35, cy - s * 1.05, cx + s * 1.15, cy + s * .45, fill=bg, outline="")
    elif key == "movement":    # lightning bolt
        pts = [cx + s * .2, cy - s, cx - s * .6, cy + s * .15, cx - s * .05, cy + s * .15,
               cx - s * .25, cy + s, cx + s * .65, cy - s * .2, cx + s * .05, cy - s * .2]
        canvas.create_polygon(pts, fill=color, outline="")
    elif key == "social":      # heart
        canvas.create_oval(cx - s * .9, cy - s * .7, cx + s * .05, cy + s * .2, fill=color, outline="")
        canvas.create_oval(cx - s * .05, cy - s * .7, cx + s * .9, cy + s * .2, fill=color, outline="")
        canvas.create_polygon(cx - s * .86, cy - s * .1, cx + s * .86, cy - s * .1, cx, cy + s * .9,
                              fill=color, outline="")
    else:                      # logo leaf/heart for YouthVital
        canvas.create_oval(cx - s, cy - s, cx + s, cy + s, fill=color, outline="")
        draw_icon(canvas, "social", cx, cy + s * .05, size * .55, COLORS["white"], color)


# ----------------------------------------------------------------- RoundedCard
class RoundedCard(tk.Frame):
    """A white (or coloured) card with rounded corners. Put widgets in .inner"""

    def __init__(self, parent, color=None, radius=18, padding=16, outer_bg=None, border=None, height=None):
        outer_bg = outer_bg or parent.cget("bg")
        super().__init__(parent, bg=outer_bg)
        self._color = color or COLORS["card"]
        self._radius = radius
        self._pad = padding
        self._border = border
        self._fixed_height = height
        self._canvas = tk.Canvas(self, bg=outer_bg, highlightthickness=0, bd=0, height=20, width=20)
        self._canvas.pack(fill="both", expand=True)
        self.inner = tk.Frame(self._canvas, bg=self._color)
        self._win = self._canvas.create_window(padding, padding, window=self.inner, anchor="nw")
        self._canvas.bind("<Configure>", self._redraw)
        self.inner.bind("<Configure>", self._redraw)

    def _redraw(self, _event=None):
        w = self._canvas.winfo_width()
        if w <= 1:
            return
        self._canvas.itemconfigure(self._win, width=max(w - 2 * self._pad, 10))
        h = self._fixed_height or (self.inner.winfo_reqheight() + 2 * self._pad)
        if int(float(self._canvas.cget("height"))) != h:
            self._canvas.configure(height=h)
        self._canvas.delete("bg")
        round_rect(self._canvas, 1, 1, w - 1, h - 1, self._radius, fill=self._color,
                   outline=self._border or self._color, tags="bg")
        self._canvas.tag_lower("bg")

    def bind_click(self, callback):
        """Make the whole card clickable (used for dashboard module cards)."""
        def bind_all(widget):
            widget.bind("<Button-1>", lambda e: callback())
            widget.configure(cursor="hand2")
            for child in widget.winfo_children():
                bind_all(child)
        bind_all(self._canvas)


# ----------------------------------------------------------------- RoundedButton
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, bg=None, fg=None, hover=None, width=None,
                 height=42, radius=21, font_size=11, outer_bg=None):
        outer_bg = outer_bg or parent.cget("bg")
        super().__init__(parent, bg=outer_bg, highlightthickness=0, bd=0, height=height,
                         width=width or 120, cursor="hand2")
        self._text = text
        self._command = command
        self._bg = bg or COLORS["dark"]
        self._fg = fg or COLORS["white"]
        self._hover = hover or COLORS["primary"]
        self._radius = radius
        self._font = font(font_size, "bold")
        self._enabled = True
        self._current = self._bg
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Enter>", lambda e: self._set_color(self._hover))
        self.bind("<Leave>", lambda e: self._set_color(self._bg))
        self.bind("<Button-1>", lambda e: self.invoke())

    @property
    def text(self):
        return self._text

    def _set_color(self, color):
        self._current = color
        self._draw()

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), int(float(self.cget("height")))
        if w <= 1:
            w = int(float(self.cget("width")))
        round_rect(self, 1, 1, w - 1, h - 1, self._radius, fill=self._current, outline=self._current)
        self.create_text(w / 2, h / 2, text=self._text, fill=self._fg, font=self._font)

    def invoke(self):
        if self._enabled and self._command:
            self._command()


# ----------------------------------------------------------------- ProgressRing
class ProgressRing(tk.Canvas):
    """Circular percentage indicator (like the reference app designs)."""

    def __init__(self, parent, size=110, thickness=10, color=None, track=None, bg=None,
                 text_color=None, sub_text="", value_size=None):
        bg = bg or parent.cget("bg")
        super().__init__(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self._size = size
        self._thick = thickness
        self._color = color or COLORS["primary"]
        self._track = track or COLORS["ring_bg"]
        self._text_color = text_color or COLORS["text"]
        self._sub = sub_text
        self._value_size = value_size or max(10, size // 5)
        self._value = 0
        self._draw()

    @property
    def value(self):
        return self._value

    def set_value(self, value, sub_text=None):
        self._value = max(0, min(100, int(value)))
        if sub_text is not None:
            self._sub = sub_text
        self._draw()

    def _draw(self):
        self.delete("all")
        p = self._thick / 2 + 2
        s = self._size
        self.create_oval(p, p, s - p, s - p, outline=self._track, width=self._thick)
        if self._value > 0:
            extent = -359.9 if self._value >= 100 else -3.6 * self._value
            self.create_arc(p, p, s - p, s - p, start=90, extent=extent, style="arc",
                            outline=self._color, width=self._thick)
        offset = -self._value_size * 0.25 if self._sub else 0
        self.create_text(s / 2, s / 2 + offset, text=f"{self._value}%", fill=self._text_color,
                         font=font(self._value_size, "bold"))
        if self._sub:
            self.create_text(s / 2, s / 2 + self._value_size * 0.85, text=self._sub,
                             fill=self._text_color, font=font(max(8, self._value_size // 3)))


# ----------------------------------------------------------------- ScrollableFrame
class ScrollableFrame(tk.Frame):
    def __init__(self, parent, bg=None):
        bg = bg or COLORS["bg"]
        super().__init__(parent, bg=bg)
        self._canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self._bar = ttk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self.inner = tk.Frame(self._canvas, bg=bg)
        self._win = self._canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self._canvas.configure(yscrollcommand=self._bar.set)
        self._canvas.pack(side="left", fill="both", expand=True)
        self._bar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<Configure>", lambda e: self._canvas.itemconfigure(self._win, width=e.width))
        self.bind("<Enter>", self._bind_wheel)
        self.bind("<Leave>", self._unbind_wheel)

    def _bind_wheel(self, _e=None):
        self.bind_all("<MouseWheel>", self._on_wheel)              # Windows / macOS
        self.bind_all("<Button-4>", lambda e: self._canvas.yview_scroll(-3, "units"))   # Linux
        self.bind_all("<Button-5>", lambda e: self._canvas.yview_scroll(3, "units"))

    def _unbind_wheel(self, _e=None):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.unbind_all(seq)

    def _on_wheel(self, event):
        step = -1 * int(event.delta / 120) if abs(event.delta) >= 120 else -1 * event.delta
        self._canvas.yview_scroll(step, "units")

    def scroll_to_top(self):
        self._canvas.yview_moveto(0)


# ----------------------------------------------------------------- form helpers
def field_label(parent, text):
    lbl = tk.Label(parent, text=text, bg=parent.cget("bg"), fg=COLORS["muted"], font=font(9, "bold"),
                   anchor="w")
    return lbl


def styled_entry(parent, variable, show=None, width=20):
    return tk.Entry(parent, textvariable=variable, show=show or "", width=width, relief="flat",
                    bg="#F3F1F8", fg=COLORS["text"], insertbackground=COLORS["text"], font=font(11),
                    highlightthickness=1, highlightbackground=COLORS["line"], highlightcolor=COLORS["primary"])


def styled_combo(parent, variable, values, width=18):
    return ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=width,
                        font=font(10))


def styled_spin(parent, variable, low, high, width=8, increment=1):
    return ttk.Spinbox(parent, textvariable=variable, from_=low, to=high, increment=increment,
                       width=width, font=font(10))


def setup_ttk_styles(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", font=font(9), rowheight=26, background=COLORS["card"],
                    fieldbackground=COLORS["card"], foreground=COLORS["text"], borderwidth=0)
    style.configure("Treeview.Heading", font=font(9, "bold"), background=COLORS["bg"],
                    foreground=COLORS["muted"], relief="flat")
    style.map("Treeview", background=[("selected", COLORS["primary_light"])],
              foreground=[("selected", COLORS["text"])])
    style.configure("TCombobox", padding=5, fieldbackground="#F3F1F8", background="#F3F1F8",
                    bordercolor=COLORS["line"], arrowsize=14)
    style.map("TCombobox", fieldbackground=[("readonly", "#F3F1F8")])
    style.configure("TSpinbox", padding=5, fieldbackground="#F3F1F8", bordercolor=COLORS["line"])
    style.configure("Vertical.TScrollbar", background=COLORS["line"], troughcolor=COLORS["bg"],
                    bordercolor=COLORS["bg"], arrowcolor=COLORS["muted"])
    root.option_add("*TCombobox*Listbox.font", font(10))


# ----------------------------------------------------------------- dialogs
class AlertDialog(tk.Toplevel):
    """Styled pop-up used for warnings, errors, info and yes/no questions."""
    KINDS = {"warning": ("!", COLORS["warning"]), "error": ("x", COLORS["danger"]),
             "info": ("i", COLORS["primary"]), "success": ("✓", COLORS["success"]),
             "question": ("?", COLORS["primary"])}

    def __init__(self, parent, title, message, kind="info", ask=False):
        global ACTIVE_DIALOG
        super().__init__(parent)
        self.result = False
        self.title(title)
        self.configure(bg=COLORS["bg"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        symbol, color = self.KINDS.get(kind, self.KINDS["info"])
        card = RoundedCard(self, padding=20, outer_bg=COLORS["bg"])
        card.pack(fill="both", expand=True, padx=14, pady=14)
        icon = tk.Canvas(card.inner, width=54, height=54, bg=COLORS["card"], highlightthickness=0)
        icon.create_oval(2, 2, 52, 52, fill=color, outline="")
        icon.create_text(27, 27, text=symbol, fill="white", font=font(20, "bold"))
        icon.pack(pady=(0, 8))
        tk.Label(card.inner, text=title, bg=COLORS["card"], fg=COLORS["text"],
                 font=font(13, "bold")).pack()
        tk.Label(card.inner, text=message, bg=COLORS["card"], fg=COLORS["muted"], font=font(10),
                 wraplength=290, justify="center").pack(pady=(6, 14))
        row = tk.Frame(card.inner, bg=COLORS["card"])
        row.pack()
        if ask:
            RoundedButton(row, "Cancel", self._no, bg=COLORS["line"], fg=COLORS["text"],
                          hover="#D8D3E6", width=120, height=38).pack(side="left", padx=5)
            RoundedButton(row, "Yes", self._yes, bg=color, hover=COLORS["dark"], width=120,
                          height=38).pack(side="left", padx=5)
        else:
            RoundedButton(row, "OK", self._yes, bg=color, hover=COLORS["dark"], width=150,
                          height=38).pack()
        self.bind("<Return>", lambda e: self._yes())
        self.bind("<Escape>", lambda e: self._no())
        self.protocol("WM_DELETE_WINDOW", self._no)
        self.update_idletasks()
        top = parent.winfo_toplevel()
        w, h = 360, self.winfo_reqheight()
        x = top.winfo_rootx() + (top.winfo_width() - w) // 2
        y = top.winfo_rooty() + (top.winfo_height() - h) // 3
        self.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")
        ACTIVE_DIALOG = self
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_set()
        self.wait_window()
        ACTIVE_DIALOG = None

    def _yes(self):
        self.result = True
        self.destroy()

    def _no(self):
        self.result = False
        self.destroy()


def show_warning(parent, title, message):
    return AlertDialog(parent, title, message, "warning").result


def show_error(parent, title, message):
    return AlertDialog(parent, title, message, "error").result


def show_info(parent, title, message):
    return AlertDialog(parent, title, message, "success").result


def ask_yes_no(parent, title, message):
    return AlertDialog(parent, title, message, "question", ask=True).result
