"""
/****************************************************************
 Class MovementModule  ("Rise & Active" - SRS Module 3)
 Implemented by: Nur Nasira binti Naser (105685)
 Superclass    : HealthModule (INHERITANCE)
 Class diagram : -workouts: Workout[]  -breaks_by_day: dict
                 +add_workout() +modify_workout() +delete_workout()
                 +find_workout(int | str) +suggest_workout() +suggest_break()
                 +total_points() +calculate_score() +show_menu() +save_to_json()
 Composition   : MovementModule 1 <>-- 0..* Workout
 Overloaded    : add_workout(Workout | dict), find_workout(int | str),
                 suggest_break(int | str)
 Overridden    : calculate_score, show_menu, save_to_json, describe
 Integration   : suggest_workout() READS sleep_quality (Sleep module) and
                 food_score (Food module) from the shared JSON (FR-3.2).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import random
from functools import singledispatchmethod

from youthvital.models.health_module import HealthModule
from youthvital.models.workout import Workout
from youthvital.utils import check_day, today_str, trace


class MovementModule(HealthModule):
    MINUTES_TARGET = 30
    STEPS_TARGET = 8000
    BREAKS_TARGET = 4
    BREAKS = {
        "Desk stretch": ["Seated spinal twist (1 min each side)", "Wrist and finger stretches",
                         "Standing hamstring reach"],
        "Strength": ["10 desk push-ups + 10 chair squats", "Wall sit for 45 seconds x 3"],
        "Cardio": ["Walk around the block", "March on the spot + 20 jumping jacks",
                   "Take the stairs up and down twice"],
    }

    def __init__(self, database, developer, matric):
        super().__init__("movement", "Rise & Active", database, developer, matric)
        self.__workouts = []            # composition: list[Workout]
        self.__breaks_by_day = {}       # day -> number of movement breaks taken
        self.__load()

    # ------------------------------------------------------------ JSON
    def __load(self):
        self.__workouts = [Workout.from_dict(w) for w in self._database.read("movement", "workouts", [])]
        self.__breaks_by_day = self._database.read("movement", "breaks_by_day", {})

    def save_to_json(self):
        self._database.write("movement", "workouts", [w.to_dict() for w in self.__workouts])
        self._database.write("movement", "breaks_by_day", self.__breaks_by_day)
        self._database.write("shared", "movement_points", self.total_points())
        trace(self, "save_to_json", f"{len(self.__workouts)} workouts")

    # ------------------------------------------------------------ queries
    @property
    def workouts(self):
        return sorted(self.__workouts, key=lambda w: (w.day, w.workout_id), reverse=True)

    def workouts_on(self, day):
        return [w for w in self.__workouts if w.day == day]

    def breaks_on(self, day):
        return int(self.__breaks_by_day.get(day, 0))

    def score_day(self):
        return self._pick_day([w.day for w in self.__workouts] + list(self.__breaks_by_day))

    def totals(self, day):
        ws = self.workouts_on(day)
        return sum(w.minutes for w in ws), sum(w.steps for w in ws), self.breaks_on(day)

    def total_points(self):
        """All Vitality Points: polymorphic points() of every workout + 2 per break."""
        return round(sum(w.points() for w in self.__workouts) + 2 * sum(self.__breaks_by_day.values()), 1)

    # ------------------------------------------------------------ ADD (overloaded)
    @singledispatchmethod
    def add_workout(self, workout):
        raise TypeError("add_workout() accepts a Workout object or a dict.")

    @add_workout.register(Workout)
    def _(self, workout):
        check_day(workout.day)                                   # (fix 3) reject invalid dates
        if self.find_workout(workout.workout_id) is not None:
            raise ValueError(f"Workout ID {workout.workout_id} already exists.")
        self.__workouts.append(workout)
        self.save_to_json()
        trace(self, "add_workout", f"(Workout) {workout.describe()}")
        return workout

    @add_workout.register(dict)
    def _(self, data):
        workout = Workout.create(data.get("level"), self._next_id(self.__workouts, "workout_id"),
                                 check_day(data.get("day")), data.get("workout_type"),   # (fix 3)
                                 data.get("minutes", 0), data.get("steps", 0))
        trace(self, "add_workout", "(dict)")
        return self.add_workout(workout)

    def modify_workout(self, workout_id, data):
        old = self.find_workout(int(workout_id))
        if old is None:
            raise KeyError(f"Workout #{workout_id} was not found.")
        merged = dict(old.to_dict(), **data)
        merged["day"] = check_day(merged["day"])                 # (fix 3) reject invalid dates
        new = Workout.create(merged["level"], old.workout_id, merged["day"], merged["workout_type"],
                             merged["minutes"], merged["steps"])
        self.__workouts[self.__workouts.index(old)] = new
        self.save_to_json()
        trace(self, "modify_workout", f"#{workout_id}")
        return new

    def delete_workout(self, workout_id):
        workout = self.find_workout(int(workout_id))
        if workout is None:
            raise KeyError(f"Workout #{workout_id} was not found.")
        self.__workouts.remove(workout)
        self.save_to_json()
        trace(self, "delete_workout", f"#{workout_id}")
        return True

    # ------------------------------------------------------------ FIND (overloaded)
    @singledispatchmethod
    def find_workout(self, query):
        raise TypeError("find_workout() accepts an int ID or a str workout type.")

    @find_workout.register(int)
    def _(self, query):
        return next((w for w in self.__workouts if w.workout_id == query), None)

    @find_workout.register(str)
    def _(self, query):
        trace(self, "find_workout", f"(str) '{query}'")
        return [w for w in self.workouts if query.lower().strip() in w.workout_type.lower()]

    # ------------------------------------------------------------ breaks (breaks_by_day)
    def log_break(self, day=None):
        """(added) record one movement break for a day."""
        day = check_day(day)
        self.__breaks_by_day[day] = self.breaks_on(day) + 1
        self.save_to_json()
        trace(self, "log_break", f"{day}: {self.__breaks_by_day[day]} breaks")
        return self.__breaks_by_day[day]

    @singledispatchmethod
    def suggest_break(self, option):
        raise TypeError("suggest_break() accepts int minutes or str category.")

    # (fix 1) break type now follows the energy level read from Sleep + Food
    BREAKS_FOR_ENERGY = {
        "Low": ["Desk stretch"],
        "Medium": ["Desk stretch", "Strength"],
        "High": ["Strength", "Cardio"],
    }

    @suggest_break.register(int)
    def _(self, option):
        minutes = max(3, min(option, 5))
        level, _, _ = self.__energy()
        category = random.choice(self.BREAKS_FOR_ENERGY[level])
        trace(self, "suggest_break", f"(int) {minutes} min, {level} energy -> {category}")
        return (f"{minutes}-minute {category} break ({level.lower()} energy): "
                f"{random.choice(self.BREAKS[category])}")

    @suggest_break.register(str)
    def _(self, option):
        # (fix 2) any capitalisation works; an unknown category is an error, not a silent fallback
        category = next((c for c in self.BREAKS if c.lower() == option.strip().lower()), None)
        if category is None:
            raise ValueError(f"Unknown break category '{option}'. "
                             f"Choose from: {', '.join(self.BREAKS)}.")
        trace(self, "suggest_break", f"(str) {category}")
        return f"{category} break: {random.choice(self.BREAKS[category])}"

    # ------------------------------------------------------------ FR-3.2 energy-adaptive workout
    def __energy(self):
        """Energy level from the shared JSON: returns (level, sleep_quality, food_score)."""
        sleep_quality = self._database.read("shared", "sleep_quality")     # written by SleepModule
        food_score = self._database.read("shared", "food_score")           # written by FoodModule
        sq = sleep_quality if sleep_quality else 3
        fs = food_score if food_score is not None else 50
        if sq <= 2:
            level = "Low"
        elif sq >= 4 and fs >= 60:
            level = "High"
        else:
            level = "Medium"
        return level, sq, fs

    def suggest_workout(self):
        level, sq, fs = self.__energy()
        minutes_today = self.totals(today_str())[0]
        if minutes_today >= self.MINUTES_TARGET:                 # (fix 4) target already met
            text = (f"Target reached ({minutes_today}/{self.MINUTES_TARGET} min today): "
                    f"10-minute cool-down stretch (Low intensity)")
        elif level == "Low":
            text = "Low energy: 15-minute restorative walk or gentle yoga (Low intensity)"
        elif level == "High":
            text = "High energy: 30-minute cardio or strength session (High intensity)"
        else:
            text = "Medium energy: 20-minute brisk walk or light cycling"
        text += f"  [sleep {sq:g}/5, food {fs:g}/100]"           # (fix 4) show why
        trace(self, "suggest_workout", f"sleep={sq}, food={fs} -> {text.split(':')[0]}")
        return text

    # ------------------------------------------------------------ overridden
    def calculate_score(self, day=None):
        """Average of minutes, steps and breaks against their targets (each capped at 100%)."""
        day = day or self.score_day()
        minutes, steps, breaks = self.totals(day)
        if not minutes and not steps and not breaks:
            return self._set_score(0)
        ratio = (min(minutes / self.MINUTES_TARGET, 1) + min(steps / self.STEPS_TARGET, 1)
                 + min(breaks / self.BREAKS_TARGET, 1)) / 3
        return self._set_score(ratio * 100)

    def show_menu(self):
        return self._print_menu(["Add Workout", "Modify Workout", "Delete Workout", "Find Workout",
                                 "Log Break", "Suggest Break", "Suggest Workout", "Total Points"])

    def describe(self):
        return f"{super().describe()} | {self.summary()}"

    def summary(self):
        minutes, steps, breaks = self.totals(self.score_day())
        return f"{minutes} min  |  {steps:,} steps  |  {self.total_points():g} pts"

    def advice(self):
        return self.suggest_workout()
