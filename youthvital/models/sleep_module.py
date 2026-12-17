"""
/****************************************************************
 Class SleepModule  ("Rest & Reset" - SRS Module 2)
 Implemented by: Azizah Hana Binti Abdul Hafiz (102460)
 Superclass    : HealthModule (INHERITANCE)
 Class diagram : -logs: SleepLog[]  -target_hours  -target_bed  -buffer_min
                 +calculate_score() +show_menu() +save_to_json() +describe()
                 +add_log() +modify_log() +delete_log() +find_log(int | str)
                 +calc_sleep_debt(days=7) +wind_down(int | str)
 Composition   : SleepModule 1 <>-- 0..* SleepLog
 Overloaded    : add_log(SleepLog | dict), find_log(int | str), wind_down(int | str)
 Overridden    : calculate_score, show_menu, save_to_json, describe
 AI Usage: Used Claude (Anthropic) to review the Sleep class diagram and help with
add_log / find_log / wind_down overloading (singledispatchmethod), calc_sleep_debt
and the score formula. Used: the method structure. Changed by me: checked the
methods against our class diagram and fixed the naming mismatches.
Tested by me with TC-S01 to TC-S04.Reviewed by the group.
****************************************************************/
"""
import random
from functools import singledispatchmethod

from youthvital.models.health_module import HealthModule
from youthvital.models.sleep_log import SleepLog
from youthvital.utils import last_n_dates, parse_time, to_int, today_str, trace


class SleepModule(HealthModule):
    WIND_DOWN = {
        "Breathing": ["4-7-8 breathing: in 4s, hold 7s, out 8s (repeat 4x)",
                      "Box breathing: 4s in, 4s hold, 4s out, 4s hold for 5 minutes"],
        "Journal": ["Write 3 things that went well today",
                    "Write tomorrow's top 3 tasks so your mind can let go"],
        "Stretch": ["Neck rolls and shoulder shrugs (2 minutes)",
                    "Child's pose + gentle forward fold (3 minutes)"],
        "Calm": ["Read 5 pages of a paper book", "Listen to one calm song with the lights dimmed"],
    }

    def __init__(self, database, developer, matric):
        super().__init__("sleep", "Rest & Reset", database, developer, matric)
        self.__logs = []                 # composition: list[SleepLog]
        self.__target_hours = 8
        self.__target_bed = "23:00"
        self.__buffer_min = 30           # screen-free minutes before bed (bedtime promise, FR-2.1)
        self.__load()

    # ------------------------------------------------------------ properties
    @property
    def logs(self):
        return sorted(self.__logs, key=lambda l: (l.day, l.log_id), reverse=True)

    @property
    def target_hours(self):
        return self.__target_hours

    @property
    def target_bed(self):
        return self.__target_bed

    @property
    def buffer_min(self):
        return self.__buffer_min

    # ------------------------------------------------------------ JSON
    def __load(self):
        self.__logs = [SleepLog.from_dict(l) for l in self._database.read("sleep", "logs", [])]
        settings = self._database.read("sleep", "settings", {})
        self.__target_hours = settings.get("target_hours", 8)
        self.__target_bed = settings.get("target_bed", "23:00")
        self.__buffer_min = settings.get("buffer_min", 30)

    def save_to_json(self):
        self._database.write("sleep", "logs", [l.to_dict() for l in self.__logs])
        self._database.write("sleep", "settings", {"target_hours": self.__target_hours,
                                                   "target_bed": self.__target_bed, "buffer_min": self.__buffer_min})
        day = self.score_day()
        self._database.write("shared", "sleep_quality", self.average_quality(day))   # read by MovementModule
        self._database.write("shared", "sleep_hours", self.counted_hours_on(day))
        trace(self, "save_to_json", f"{len(self.__logs)} logs")

    def set_targets(self, target_hours, target_bed, buffer_min):
        """(added) bedtime promise settings."""
        parse_time(target_bed)
        self.__target_hours = to_int(target_hours, "Target hours", 4, 12)
        self.__target_bed = target_bed.strip()
        self.__buffer_min = to_int(buffer_min, "Screen-free buffer", 0, 180)
        self.save_to_json()
        trace(self, "set_targets", f"{self.__target_hours}h, bed {self.__target_bed}, buffer {self.__buffer_min} min")

    # ------------------------------------------------------------ queries
    def logs_on(self, day):
        return [l for l in self.__logs if l.day == day]

    def score_day(self):
        return self._pick_day([l.day for l in self.__logs])

    def counted_hours_on(self, day):
        return round(sum(l.counted_hours() for l in self.logs_on(day)), 2)   # polymorphic counted_hours()

    def average_quality(self, day):
        logs = self.logs_on(day)
        return round(sum(l.quality for l in logs) / len(logs), 1) if logs else 0

    def screen_free_compliance(self, day):
        """% of night logs where screen_free_min >= buffer_min (FR-2.1)."""
        nights = [l for l in self.logs_on(day) if l.TYPE == "Night sleep"]
        if not nights:
            return 0
        return round(100 * sum(1 for l in nights if l.screen_free_min >= self.__buffer_min) / len(nights))

    # ------------------------------------------------------------ ADD (overloaded)
    @singledispatchmethod
    def add_log(self, log):
        raise TypeError("add_log() accepts a SleepLog object or a dict.")

    @add_log.register(SleepLog)
    def _(self, log):
        if self.find_log(log.log_id) is not None:
            raise ValueError(f"Log ID {log.log_id} already exists.")
        self.__logs.append(log)
        self.save_to_json()
        trace(self, "add_log", f"(SleepLog) {log.describe()}")
        return log

    @add_log.register(dict)
    def _(self, data):
        log = SleepLog.create(data.get("type"), self._next_id(self.__logs, "log_id"), data.get("day") or today_str(),
                              data.get("bed_time", ""), data.get("wake_time", ""), data.get("quality", 3),
                              data.get("screen_free_min", 0))
        trace(self, "add_log", "(dict)")
        return self.add_log(log)

    def modify_log(self, log_id, data):
        old = self.find_log(int(log_id))
        if old is None:
            raise KeyError(f"Sleep log #{log_id} was not found.")
        merged = dict(old.to_dict(), **data)
        new = SleepLog.create(merged["type"], old.log_id, merged["day"], merged["bed_time"], merged["wake_time"],
                              merged["quality"], merged["screen_free_min"])
        self.__logs[self.__logs.index(old)] = new
        self.save_to_json()
        trace(self, "modify_log", f"#{log_id}")
        return new

    def delete_log(self, log_id):
        log = self.find_log(int(log_id))
        if log is None:
            raise KeyError(f"Sleep log #{log_id} was not found.")
        self.__logs.remove(log)
        self.save_to_json()
        trace(self, "delete_log", f"#{log_id}")
        return True

    # ------------------------------------------------------------ FIND (overloaded)
    @singledispatchmethod
    def find_log(self, query):
        raise TypeError("find_log() accepts an int ID or a str day (YYYY-MM-DD).")

    @find_log.register(int)
    def _(self, query):
        return next((l for l in self.__logs if l.log_id == query), None)

    @find_log.register(str)
    def _(self, query):
        trace(self, "find_log", f"(str) day '{query}'")
        return [l for l in self.logs if l.day.startswith(query.strip())]

    # ------------------------------------------------------------ FR-2.2 sleep debt
    def calc_sleep_debt(self, days=7):
        debt = 0.0
        for d in last_n_dates(days):
            if self.logs_on(d):
                debt += max(self.__target_hours - self.counted_hours_on(d), 0)
        return round(debt, 1)

    # ------------------------------------------------------------ FR-2.3 wind-down coach (overloaded)
    @singledispatchmethod
    def wind_down(self, option):
        raise TypeError("wind_down() accepts int count or str category.")

    @wind_down.register(int)
    def _(self, option):
        pool = [a for acts in self.WIND_DOWN.values() for a in acts]
        trace(self, "wind_down", f"(int) {option} activities")
        return random.sample(pool, max(1, min(option, len(pool))))

    @wind_down.register(str)
    def _(self, option):
        trace(self, "wind_down", f"(str) {option}")
        return list(self.WIND_DOWN.get(option, self.WIND_DOWN["Calm"]))

    # ------------------------------------------------------------ overridden
    def calculate_score(self, day=None):
        """50% counted hours vs target + 30% quality + 20% screen-free compliance."""
        day = day or self.score_day()
        if not self.logs_on(day):
            return self._set_score(0)
        hours_part = min(self.counted_hours_on(day) / self.__target_hours, 1.0) * 50
        quality_part = self.average_quality(day) / 5 * 30
        return self._set_score(hours_part + quality_part + self.screen_free_compliance(day) / 100 * 20)

    def show_menu(self):
        return self._print_menu(["Add Log", "Modify Log", "Delete Log", "Find Log", "Sleep Debt",
                                 "Wind-down Routine", "Set Targets"])

    def describe(self):
        return f"{super().describe()} | {self.summary()}"

    def summary(self):
        return f"{self.counted_hours_on(self.score_day())}h slept  |  debt {self.calc_sleep_debt(7)}h"

    def advice(self):
        day = self.score_day()
        if not self.logs_on(day):
            return "Log last night's sleep to see your Rest score."
        debt = self.calc_sleep_debt(7)
        if debt >= 5:
            return f"Sleep debt is {debt}h this week. Aim for bed by {self.__target_bed} tonight."
        if self.screen_free_compliance(day) < 100:
            return f"Try a {self.__buffer_min}-minute screen-free buffer before bed tonight."
        return "Nice rhythm! Keep your bedtime promise tonight."
