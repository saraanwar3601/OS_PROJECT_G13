"""
/****************************************************************
 Class SleepPage  (UI for SleepModule - "Rest & Reset")
 Implemented by: Azizah Hana Binti Abdul Hafiz (102460)
 Superclass    : ModulePage (overrides all abstract hooks)
 Calls         : add_log, modify_log, delete_log, find_log(int|str),
                 calc_sleep_debt, wind_down(int|str), set_targets
 AI Usage: Used Claude (Anthropic) for the Sleep page layout (log form, table,
 This week card). Used: the layout. Changed by me: checked the buttons and
 messages in the running app. Tested by me in the running app. Reviewed by the group.
****************************************************************/
"""
import tkinter as tk

from youthvital.gui import widgets
from youthvital.gui.module_page import ModulePage
from youthvital.gui.theme import COLORS
from youthvital.models.sleep_log import LOG_TYPES
from youthvital.utils import today_str


class SleepPage(ModulePage):
    MODULE_KEY = "sleep"
    SUBTITLE = "Bedtime promise, sleep debt & wind-down coach"
    FORM_TITLE = "Log sleep or a nap"
    RECORD = "Log"
    FIND_HINT = "day, e.g. 2026-12"

    def build_form(self, form):
        self.add_field(form, 0, 0, "DAY (WAKE-UP DATE)", "day", default=today_str())
        self.add_field(form, 0, 1, "TYPE", "type", "combo", LOG_TYPES, "Night sleep")
        self.add_field(form, 1, 0, "BED TIME (HH:MM)", "bed_time", default="23:00")
        self.add_field(form, 1, 1, "WAKE TIME (HH:MM)", "wake_time", default="07:00")
        self.add_field(form, 2, 0, "QUALITY (1-5)", "quality", "combo", ["1", "2", "3", "4", "5"], "3")
        self.add_field(form, 2, 1, "SCREEN-FREE MIN", "screen_free_min", "spin", default=30, low=0, high=240)

    def read_form(self):
        return self.get_values()

    def fill_form(self, log):
        self.set_values(**log.to_dict())

    def clear_form(self):
        self.set_values(day=today_str(), type="Night sleep", bed_time="23:00", wake_time="07:00", quality="3",
                        screen_free_min=30)

    def get_columns(self):
        return [("id", "ID", 30), ("day", "Day", 74), ("type", "Type", 78), ("time", "Bed-Wake", 82),
                ("hours", "Counted", 56), ("q", "Q", 28)]

    def all_records(self):
        return self._module.logs

    def record_id(self, log):
        return log.log_id

    def record_row(self, log):
        return (log.log_id, log.day, log.TYPE, f"{log.bed_time}-{log.wake_time}", f"{log.counted_hours()}h",
                log.quality)

    def add_record(self, data):
        return self._module.add_log(data)

    def modify_record(self, rid, data):
        return self._module.modify_log(rid, data)

    def delete_record(self, rid):
        return self._module.delete_log(rid)

    def find_record(self, query):
        return self._module.find_log(query)

    # ---- tools
    def build_tools(self, parent):
        self.section_title(parent, "This week")
        self._week = self.tool_label(parent, bold=True)
        self.spacer(parent)
        self.section_title(parent, "Bedtime promise", "target_hours, target_bed and buffer_min of SleepModule.")
        grid = tk.Frame(parent, bg=COLORS["card"])
        grid.pack(fill="x")
        self._targets = {}
        for i, (key, label) in enumerate([("target_hours", "TARGET HOURS"), ("target_bed", "TARGET BED"),
                                          ("buffer_min", "BUFFER (MIN)")]):
            grid.columnconfigure(i, weight=1, uniform="t")
            cell = tk.Frame(grid, bg=COLORS["card"])
            cell.grid(row=0, column=i, sticky="ew", padx=3)
            widgets.field_label(cell, label).pack(fill="x")
            self._targets[key] = tk.StringVar(value=str(getattr(self._module, key)))
            widgets.styled_entry(cell, self._targets[key], width=6).pack(fill="x", ipady=4)
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(8, 10))
        self.small_button(row, "Save Targets", self.on_save_targets)

        self.section_title(parent, "Wind-down coach", "5-minute offline activities instead of late-night scrolling.")
        row = tk.Frame(parent, bg=COLORS["card"])
        row.pack(fill="x", pady=(0, 6))
        self._category = tk.StringVar(value="3 activities")
        widgets.styled_combo(row, self._category, ["3 activities", "Breathing", "Journal", "Stretch", "Calm"],
                             width=11).pack(side="left", padx=(0, 8))
        self.small_button(row, "Wind Down", self.on_wind_down)
        self._routine = self.tool_label(parent, "Choose and press Wind Down.", color=COLORS["muted"])

    def on_save_targets(self):
        t = {k: v.get() for k, v in self._targets.items()}
        try:
            self._module.set_targets(t["target_hours"], t["target_bed"], t["buffer_min"])
        except ValueError as error:
            self.warn(str(error))
            return
        self.refresh()
        self.flash("✓ Bedtime promise saved")

    def on_wind_down(self):
        choice = self._category.get()
        steps = self._module.wind_down(3) if choice[0].isdigit() else self._module.wind_down(choice)   # overloaded
        self._routine.configure(text="\n".join(f"•  {s}" for s in steps), fg=COLORS["text"])

    def refresh_tools(self):
        day = self._module.score_day()
        self._week.configure(text=f"Sleep debt (7 days): {self._module.calc_sleep_debt(7)} h      "
                                  f"Screen-free kept: {self._module.screen_free_compliance(day)}%")
