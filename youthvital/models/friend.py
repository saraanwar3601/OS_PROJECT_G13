"""
/****************************************************************
 Class SocialPage  (UI for SocialModule - "Bond & Connect")
 Implemented by: NUR SARA AISYAH (108409)
 Superclass    : ModulePage (overrides all abstract hooks + build_top)
 Calls         : check_in(str), add_friend(str), modify_friend,
                 delete_friend, find_friend(int friend id | str name),
                 mark_contacted, overdue_friends, suggest_outing,
                 get_icebreaker
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk

from youthvital.gui import widgets
from youthvital.gui.module_page import ModulePage
from youthvital.gui.theme import COLORS, font
from youthvital.models.social_module import SocialModule
from youthvital.utils import today_str


class SocialPage(ModulePage):
    MODULE_KEY = "social"
    SUBTITLE = "Social battery check-in and friendship pinger"
    FORM_TITLE = "Friendship pinger"
    RECORD = "Friend"
    FIND_HINT = "name, or friend ID"

    # ---- mood check-in card (above the friend form)
    def build_top(self, body):
        card = widgets.RoundedCard(body, padding=16)
        card.pack(fill="x", padx=16, pady=(0, 10))
        self.section_title(card.inner, "Mood check-in", "How is your social battery right now?")
        grid = tk.Frame(card.inner, bg=COLORS["card"])
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=2, uniform="c")
        grid.columnconfigure(1, weight=1, uniform="c")
        self._mood = tk.StringVar(value=self._module.mood or "Normal")
        self._energy = tk.StringVar(value=str(self._module.energy))
        for col, (label, widget_fn) in enumerate([
                ("MOOD", lambda p: widgets.styled_combo(p, self._mood, SocialModule.MOOD_LEVELS)),
                ("ENERGY (1-5)", lambda p: widgets.styled_spin(p, self._energy, 1, 5))]):
            cell = tk.Frame(grid, bg=COLORS["card"])
            cell.grid(row=0, column=col, sticky="ew", padx=3)
            widgets.field_label(cell, label).pack(fill="x")
            widget_fn(cell).pack(fill="x", ipady=2)
        row = tk.Frame(card.inner, bg=COLORS["card"])
        row.pack(fill="x", pady=(8, 0))
        self.small_button(row, "Check In", self.on_check_in, width=110)
        self._checkin_label = tk.Label(row, bg=COLORS["card"], fg=COLORS["muted"], font=font(9), anchor="w")
        self._checkin_label.pack(side="left", padx=6)

    def on_check_in(self):
        try:
            self._module.check_in(self._mood.get(), self._energy.get())    # overloaded check_in(str)
        except ValueError as error:
            self.warn(str(error))
            return
        self.refresh()
        self.flash(f"✓ Checked in as {self._mood.get()}")

    # ---- friend form
    def build_form(self, form):
        self.add_field(form, 0, 0, "FRIEND NAME", "name")
        self.add_field(form, 0, 1, "CONNECT EVERY (DAYS)", "interval_days", "spin", default=7, low=1, high=90)

    def read_form(self):
        return self.get_values()

    def fill_form(self, friend):
        self.set_values(name=friend.name, interval_days=friend.interval_days)

    def clear_form(self):
        self.set_values(name="", interval_days=7)

    def get_columns(self):
        return [("no", "ID", 30), ("name", "Friend", 74), ("every", "Every", 54), ("last", "Last contact", 82),
                ("status", "Status", 128)]

    def all_records(self):
        return self._module.friends

    def record_id(self, friend):
        return friend.name

    def record_row(self, friend):
        return (friend.friend_id, friend.name, f"{friend.interval_days} days", friend.last_contact, friend.status_text())

    def record_tags(self, friend):
        return ("warn",) if friend.is_overdue() else ()

    def record_by_iid(self, iid):
        return self._module.find_friend(iid)

    def add_record(self, data):
        return self._module.add_friend(data["name"], data["interval_days"])     # overloaded add_friend(str)

    def modify_record(self, rid, data):
        return self._module.modify_friend(rid, data["interval_days"], data["name"])   # name can be renamed too

    def delete_record(self, rid):
        return self._module.delete_friend(rid)

    def find_record(self, query):
        result = self._module.find_friend(query)                             # overloaded find_friend(int | str)
        if isinstance(query, str):
            return [result] if result else [f for f in self._module.friends if query.lower() in f.name.lower()]
        return result

    def status_text(self, score):
        day = self._module.check_in_day
        return f"{self._module.status_label(score)} · {'Today' if day == today_str() else (day or 'no check-in')}"

    # ---- tools
    def build_tools(self, parent):
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(0, 10))
        self.small_button(row, "Mark Contacted", self.on_mark_contacted, width=140)
        self._overdue = self.tool_label(parent, color=COLORS["danger"])
        self.spacer(parent)
        self.section_title(parent, "Suggested outings", "Activities where suitable_for(your energy) is true.")
        self._outings = self.tool_label(parent)
        self.spacer(parent)
        self.section_title(parent, "Icebreaker")
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(0, 6))
        self.small_button(row, "Get Icebreaker", self.on_icebreaker, width=140)
        self._ice = self.tool_label(parent, "Press Get Icebreaker for a conversation starter.", color=COLORS["muted"])

    def on_mark_contacted(self):
        if self._selected_id is None:
            self.warn("Select a friend in the table first.", "No friend selected")
            return
        name = self._selected_id
        self._module.mark_contacted(name)
        self.on_clear()
        self.refresh()
        self.flash(f"✓ Marked {name} as contacted today")

    def on_icebreaker(self):
        self._ice.configure(text=f"\"{self._module.get_icebreaker()}\"", fg=COLORS["text"])

    def refresh_tools(self):
        overdue = self._module.overdue_friends()
        self._overdue.configure(text=("Losing touch with: " + ", ".join(f.name for f in overdue)) if overdue
                                else "You're in touch with everyone on your list.")
        self._outings.configure(text="\n".join(f"•  {a.describe()}" for a in self._module.suggest_outing()))
        mood = self._module.mood
        self._checkin_label.configure(text=f"Now: {mood}, energy {self._module.energy}/5" if mood else "No check-in yet")
