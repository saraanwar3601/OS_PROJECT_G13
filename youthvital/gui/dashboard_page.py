"""
/****************************************************************
 Class DashboardPage  (BasePage subclass) - the page after login
 Implemented by: All members (integration)
 Purpose : Shows Dashboard.vitality_score(), one card per HealthModule
           (calculate_score + summary), a score breakdown chart and the
           weakest_module() tip. Clicking a card opens that module.
           The page only uses the HealthModule interface - it never
           needs to know which subclass a module is (polymorphism).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk
from datetime import date

from youthvital.gui import widgets
from youthvital.gui.base_page import BasePage
from youthvital.gui.theme import COLORS, MODULE_COLORS, font

CARD_TITLES = {"food": "Food", "sleep": "Sleep", "movement": "Movement", "social": "Well-being"}


class DashboardPage(BasePage):
    def build(self):
        dash = self._app.dashboard
        self.make_header(f"Hello, {self._app.account.first_name}!", date.today().strftime("%A, %d %B %Y"),
                         right_button=("Log out", self._app.logout))
        scroll = widgets.ScrollableFrame(self)
        scroll.pack(fill="both", expand=True)
        body = scroll.inner

        vcard = widgets.RoundedCard(body, color=COLORS["dark"], padding=18)
        vcard.pack(fill="x", padx=16, pady=(6, 12))
        row = tk.Frame(vcard.inner, bg=COLORS["dark"])
        row.pack(fill="x")
        self._ring = widgets.ProgressRing(row, size=124, thickness=12, color="#FFC857", track="#3A3552",
                                          bg=COLORS["dark"], text_color="white", sub_text="Vitality")
        self._ring.pack(side="left")
        right = tk.Frame(row, bg=COLORS["dark"])
        right.pack(side="left", fill="both", expand=True, padx=(16, 0))
        tk.Label(right, text="VITALITY SCORE", bg=COLORS["dark"], fg="#A9A3C7", font=font(8, "bold"),
                 anchor="w").pack(fill="x")
        self._grade = tk.Label(right, bg=COLORS["dark"], fg="white", font=font(17, "bold"), anchor="w")
        self._grade.pack(fill="x")
        tk.Label(right, text="Food, Sleep, Movement and Connection\neach count 25% (SRS formula)",
                 bg=COLORS["dark"], fg="#A9A3C7", font=font(8), anchor="w", justify="left").pack(fill="x", pady=(4, 0))

        holder = tk.Frame(body, bg=COLORS["bg"])
        holder.pack(fill="x", padx=18, pady=(4, 2))
        self.section_title(holder, "Your modules", "Tap a card to update or check your progress.")
        grid = tk.Frame(body, bg=COLORS["bg"])
        grid.pack(fill="x", padx=12)
        grid.columnconfigure(0, weight=1, uniform="c")
        grid.columnconfigure(1, weight=1, uniform="c")
        self._cards = {}
        for i, module in enumerate(dash.modules):
            self._cards[module.key] = self._make_card(grid, module, i // 2, i % 2)

        ccard = widgets.RoundedCard(body, padding=16)
        ccard.pack(fill="x", padx=16, pady=(12, 0))
        self.section_title(ccard.inner, "Score breakdown", "Each module's contribution to your Vitality Score")
        self._chart = tk.Canvas(ccard.inner, height=150, bg=COLORS["card"], highlightthickness=0)
        self._chart.pack(fill="x")
        self._chart.bind("<Configure>", lambda e: self._draw_chart())

        tcard = widgets.RoundedCard(body, color=COLORS["primary_light"], padding=16)
        tcard.pack(fill="x", padx=16, pady=(12, 18))
        self._tip_title = tk.Label(tcard.inner, bg=COLORS["primary_light"], fg=COLORS["primary"],
                                   font=font(10, "bold"), anchor="w")
        self._tip_title.pack(fill="x")
        self._tip = tk.Label(tcard.inner, bg=COLORS["primary_light"], fg=COLORS["text"], font=font(10),
                             anchor="w", justify="left", wraplength=360)
        self._tip.pack(fill="x", pady=(4, 0))

    def _make_card(self, grid, module, r, c):
        colors = MODULE_COLORS[module.key]
        card = widgets.RoundedCard(grid, color=colors["light"], padding=14)
        card.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)
        top = tk.Frame(card.inner, bg=colors["light"])
        top.pack(fill="x")
        icon = tk.Canvas(top, width=36, height=36, bg=colors["light"], highlightthickness=0)
        icon.create_oval(1, 1, 35, 35, fill="white", outline="")
        widgets.draw_icon(icon, module.key, 18, 18, 20, colors["main"], "white")
        icon.pack(side="left", anchor="n")
        ring = widgets.ProgressRing(top, size=66, thickness=7, color=colors["main"], track="white",
                                    bg=colors["light"], value_size=12)
        ring.pack(side="right")
        tk.Label(card.inner, text=CARD_TITLES[module.key], bg=colors["light"], fg=COLORS["text"],
                 font=font(12, "bold"), anchor="w").pack(fill="x", pady=(6, 0))
        tk.Label(card.inner, text=module.name, bg=colors["light"], fg=COLORS["muted"], font=font(8),
                 anchor="w").pack(fill="x")
        summary = tk.Label(card.inner, bg=colors["light"], fg=COLORS["text"], font=font(8), anchor="w",
                           justify="left", wraplength=160)
        summary.pack(fill="x", pady=(6, 4))
        status = tk.Label(card.inner, bg=colors["light"], fg=colors["main"], font=font(9, "bold"), anchor="w")
        status.pack(fill="x")
        card.bind_click(lambda k=module.key: self._app.show_page(k))
        return {"ring": ring, "summary": summary, "status": status}

    def refresh(self):
        dash = self._app.dashboard
        score = dash.vitality_score()
        self._ring.set_value(score)
        self._grade.configure(text=dash.grade(score))
        self._scores = []
        for m in dash.modules:
            value = m.calculate_score()
            self._scores.append((CARD_TITLES[m.key], value, MODULE_COLORS[m.key]["main"]))
            w = self._cards[m.key]
            w["ring"].set_value(round(value))
            w["summary"].configure(text=m.summary())
            w["status"].configure(text=f"{m.status_label(value)}   Open →")
        weakest = dash.weakest_module()
        self._tip_title.configure(text=f"Focus today: {weakest.name}")
        self._tip.configure(text=weakest.advice())
        self._draw_chart()

    def _draw_chart(self):
        c = self._chart
        c.delete("all")
        w = c.winfo_width()
        if w <= 1 or not hasattr(self, "_scores"):
            return
        label_w, top = 82, 6
        bar_h, gap = 18, 18
        for i, (name, value, color) in enumerate(self._scores):
            y = top + i * (bar_h + gap) + 10
            c.create_text(0, y, text=name, anchor="w", font=font(9), fill=COLORS["text"])
            x0, x1 = label_w, w - 46
            c.create_line(x0, y, x1, y, fill=COLORS["ring_bg"], width=bar_h, capstyle="round")
            if value > 0:
                c.create_line(x0, y, x0 + (x1 - x0) * value / 100, y, fill=color, width=bar_h, capstyle="round")
            c.create_text(w - 2, y, text=f"{value:g}%", anchor="e", font=font(9, "bold"), fill=COLORS["text"])
