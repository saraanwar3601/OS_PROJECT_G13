"""
/****************************************************************
 Class HealthModule  (ABSTRACT superclass of the 4 modules)
 Implemented by: All members (shared)
 Class diagram : #key: str, #name: str, #score: float (0-100),
                 #developer, #matric
                 +calculate_score() +show_menu() +save_to_json() +describe()
 Purpose : Everything the four modules have in common. The four
           methods are overridden by FoodModule, SleepModule,
           MovementModule and SocialModule (POLYMORPHISM). The
           Dashboard only uses this interface.
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from abc import ABC, abstractmethod

from youthvital.utils import clamp, today_str, trace


class HealthModule(ABC):
    def __init__(self, key, name, database, developer, matric):
        self._key = key
        self._name = name
        self._score = 0.0
        self._developer = developer
        self._matric = matric
        self._database = database        # dependency on JSONDatabase (dashed arrow)

    # ------------------------------------------------------------ read-only properties
    @property
    def key(self):
        return self._key

    @property
    def name(self):
        return self._name

    @property
    def score(self):
        return self._score

    @property
    def developer(self):
        return self._developer

    @property
    def matric(self):
        return self._matric

    # ------------------------------------------------------------ helpers for subclasses
    def _set_score(self, value):
        self._score = round(clamp(value), 1)
        return self._score

    @staticmethod
    def _next_id(items, attr):
        return max([getattr(i, attr) for i in items], default=0) + 1

    @staticmethod
    def _pick_day(days):
        """Today if there is data today, otherwise the most recent day with data."""
        today = today_str()
        days = sorted(set(days))
        return today if (today in days or not days) else days[-1]

    @staticmethod
    def status_label(score):
        if score >= 80:
            return "Excellent"
        if score >= 60:
            return "Good"
        if score >= 40:
            return "Fair"
        if score > 0:
            return "Needs care"
        return "No data"

    # ------------------------------------------------------------ the 4 methods from the diagram
    @abstractmethod
    def calculate_score(self, day=None):
        """Return the module score 0-100 and store it in #score."""

    @abstractmethod
    def show_menu(self):
        """Return (and print) the list of actions this module offers."""

    @abstractmethod
    def save_to_json(self):
        """Write this module's objects to the JSONDatabase."""

    def describe(self):
        text = f"{self._name} - developed by {self._developer} ({self._matric})"
        trace(self, "describe", text)
        return text

    def _print_menu(self, options):
        trace(self, "show_menu", " | ".join(options))
        return list(options)

    def __str__(self):
        return f"{type(self).__name__}(score={self._score})"
