"""
/****************************************************************
 Class FoodPage  (UI for FoodModule - "Fuel & Nourish")
 Implemented by: <Member 1 Name> (<Matric 1>)
 Superclass    : ModulePage (overrides all abstract hooks)
 Calls         : add_meal, modify_meal, delete_meal, find_meal(int|str),
                 log_water, predict_crash, recommend(str)
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk
from datetime import datetime

from youthvital.gui import widgets
from youthvital.gui.module_page import ModulePage
from youthvital.gui.theme import COLORS, font
from youthvital.models.meal import MEAL_TYPES
from youthvital.utils import today_str


class FoodPage(ModulePage):
    MODULE_KEY = "food"
    SUBTITLE = "Log meals by type - no calorie counting"
    FORM_TITLE = "Log a meal"
    RECORD = "Meal"
    FIND_HINT = "food name, e.g. rice"

    # ---- form
    def build_form(self, form):
        self.add_field(form, 0, 0, "DAY (YYYY-MM-DD)", "day", default=today_str())
        self.add_field(form, 0, 1, "TIME (HH:MM)", "time", default=datetime.now().strftime("%H:%M"))
        self.add_field(form, 1, 0, "FOOD NAME", "food_name", span=2)
        self.add_field(form, 2, 0, "MEAL TYPE", "type", "combo", MEAL_TYPES, "Whole Food", span=2)

    def read_form(self):
        return self.get_values()

    def fill_form(self, meal):
        self.set_values(**meal.to_dict())

    def clear_form(self):
        self.set_values(day=today_str(), time=datetime.now().strftime("%H:%M"), food_name="", type="Whole Food")

    # ---- table
    def get_columns(self):
        return [("id", "ID", 34), ("day", "Day", 78), ("time", "Time", 44), ("food", "Food", 110), ("type", "Type", 100)]

    def all_records(self):
        return self._module.meals

    def record_id(self, meal):
        return meal.meal_id

    def record_row(self, meal):
        return (meal.meal_id, meal.day, meal.time, meal.food_name, meal.TYPE)

    def record_tags(self, meal):
        return ("warn",) if meal.sugar_load() >= 3 else ()

    # ---- operations (class diagram methods)
    def add_record(self, data):
        return self._module.add_meal(data)                 # overloaded add_meal(dict)

    def modify_record(self, rid, data):
        return self._module.modify_meal(rid, data)

    def delete_record(self, rid):
        return self._module.delete_meal(rid)

    def find_record(self, query):
        return self._module.find_meal(query)               # overloaded find_meal(int | str)

    # ---- tools
    def build_tools(self, parent):
        self.section_title(parent, "Water today", "Each drop is one glass (target 8).")
        self._drops = tk.Canvas(parent, height=34, bg=COLORS["card"], highlightthickness=0)
        self._drops.pack(fill="x")
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(6, 10))
        self.small_button(row, "+1 Glass", lambda: self.on_water(1), width=100)
        self.small_button(row, "-1 Glass", lambda: self.on_water(-1), width=100)

        self.section_title(parent, "Energy crash predictor")
        self._crash = self.tool_label(parent)
        self.spacer(parent)

        self.section_title(parent, "Easy-Healthy meal recommender", "How much prep time do you have?")
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(0, 6))
        self._prep = tk.StringVar(value="10 mins")
        widgets.styled_combo(row, self._prep, ["5 mins", "10 mins", "20 mins"], width=10).pack(side="left", padx=(0, 8))
        self.small_button(row, "Recommend Meal", self.on_recommend)
        self._ideas = self.tool_label(parent, "Pick a prep time and press Recommend Meal.", color=COLORS["muted"])

    def on_water(self, change):
        self._module.log_water(today_str(), change)
        self.refresh()

    def on_recommend(self):
        ideas = self._module.recommend(self._prep.get())   # overloaded recommend(str)
        self._ideas.configure(text="\n".join(f"•  {i}" for i in ideas), fg=COLORS["text"])

    def refresh_tools(self):
        glasses = self._module.get_water(today_str())
        target = self._module.WATER_TARGET
        c = self._drops
        c.delete("all")
        for i in range(target):
            x = 6 + i * 34
            c.create_oval(x, 4, x + 26, 30, fill=self._colors["main"] if i < glasses else self._colors["light"], outline="")
        c.create_text(12 + target * 34, 17, text=f"{glasses}/{target}", anchor="w", font=font(10, "bold"),
                      fill=COLORS["text"])
        crash = self._module.predict_crash()
        self._crash.configure(text=crash or "Low sugar load - steady energy expected.",
                              fg=COLORS["danger"] if crash else COLORS["success"])
