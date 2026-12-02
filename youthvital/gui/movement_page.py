"""
/****************************************************************
 Class MovementPage  (UI for MovementModule - "Rise & Active")
 Implemented by: NUR NASIRA BINTI NASER (105685)
 Superclass    : ModulePage (overrides all abstract hooks)
 Calls         : add_workout, modify_workout, delete_workout,
                 find_workout(int|str), log_break, suggest_break(int|str),
                 suggest_workout, total_points, calculate_score, show_menu, save_to_json.
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk

from youthvital.gui import widgets
from youthvital.gui.module_page import ModulePage
from youthvital.gui.theme import COLORS
from youthvital.models.workout import WORKOUT_TYPES
from youthvital.utils import today_str


class MovementPage(ModulePage):
    MODULE_KEY = "movement"
    SUBTITLE = "Break the sedentary trap and earn Vitality Points"
    FORM_TITLE = "Log a workout"
    RECORD = "Workout"
    FIND_HINT = "type, e.g. walk"

    def build_form(self, form):
        self.add_field(form, 0, 0, "DAY (YYYY-MM-DD)", "day", default=today_str())
        self.add_field(form, 0, 1, "INTENSITY", "level", "combo", ["Low", "High"], "Low")
        self.add_field(form, 1, 0, "WORKOUT TYPE", "workout_type", "combo", WORKOUT_TYPES, "Walking", span=2)
        self.add_field(form, 2, 0, "MINUTES", "minutes", "spin", default=20, low=0, high=600)
        self.add_field(form, 2, 1, "STEPS", "steps", default=0)

    def read_form(self):
        return self.get_values()

    def fill_form(self, workout):
        self.set_values(**workout.to_dict())

    def clear_form(self):
        self.set_values(day=today_str(), level="Low", workout_type="Walking", minutes=20, steps=0)

    def get_columns(self):
        return [("id", "ID", 32), ("day", "Day", 76), ("type", "Type", 96), ("lvl", "Level", 44),
                ("min", "Min", 36), ("steps", "Steps", 52), ("pts", "Pts", 36)]

    def all_records(self):
        return self._module.workouts

    def record_id(self, w):
        return w.workout_id

    def record_row(self, w):
        return (w.workout_id, w.day, w.workout_type, w.intensity_level(), w.minutes, f"{w.steps:,}", f"{w.points():g}")

    def add_record(self, data):
        return self._module.add_workout(data)

    def modify_record(self, rid, data):
        return self._module.modify_workout(rid, data)

    def delete_record(self, rid):
        return self._module.delete_workout(rid)

    def find_record(self, query):
        return self._module.find_workout(query)

    # ---- tools
    def build_tools(self, parent):
        self.section_title(parent, "Vitality Points", "Low intensity = minutes / 5, High = minutes x 2 / 5, +2 per break.")
        self._points = self.tool_label(parent, bold=True, color=self._colors["main"], size=16)
        self._targets = self.tool_label(parent, color=COLORS["muted"])
        self.spacer(parent)

        self.section_title(parent, "Movement breaks today", "Every 60 minutes of sitting, take a 3-5 minute break.")
        self._breaks = self.tool_label(parent, bold=True)
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(6, 6))
        self.small_button(row, "Log Break", self.on_log_break, width=100)
        self._break_choice = tk.StringVar(value="3 min")
        widgets.styled_combo(row, self._break_choice, ["3 min", "4 min", "5 min", "Desk stretch", "Strength", "Cardio"],
                             width=11).pack(side="left", padx=(0, 6))
        self.small_button(row, "Suggest Break", self.on_suggest_break, width=120)
        self._break = self.tool_label(parent, "", color=COLORS["muted"])
        self.spacer(parent)

        self.section_title(parent, "Energy-adaptive workout",
                           "suggest_workout() reads sleep_quality and food_score from the shared JSON.")
        self._workout = self.tool_label(parent, bold=True)
        self._reason = self.tool_label(parent, color=COLORS["muted"])

    def on_log_break(self):
        self._module.log_break(today_str())
        self.refresh()
        self.flash("✓ Break logged (+2 points)")

    def on_suggest_break(self):
        choice = self._break_choice.get()
        text = self._module.suggest_break(int(choice.split()[0])) if choice[0].isdigit() \
            else self._module.suggest_break(choice)                     # overloaded suggest_break(int | str)
        self._break.configure(text=text, fg=COLORS["text"])

    def refresh_tools(self):
        m = self._module
        self._points.configure(text=f"{m.total_points():g} pts")
        self._targets.configure(text=f"Daily targets: {m.MINUTES_TARGET} min · {m.STEPS_TARGET:,} steps · "
                                     f"{m.BREAKS_TARGET} breaks")
        self._breaks.configure(text=f"{m.breaks_on(today_str())} / {m.BREAKS_TARGET} breaks")
        self._workout.configure(text=m.suggest_workout())
        db = self._app.dashboard.database
        sq, fs = db.read("shared", "sleep_quality"), db.read("shared", "food_score")
        self._reason.configure(text=f"Sleep quality {sq if sq is not None else '-'} / 5 (Sleep module) · "
                                    f"Nourishment {fs if fs is not None else '-'}% (Food module)")
