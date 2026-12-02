"""
/****************************************************************
 Classes Workout (abstract), LowIntensityWorkout, HighIntensityWorkout
 Implemented by: <Member 3 Name> (<Matric 3>)  -- Movement module
 Class diagram : Workout: -workout_id -day -workout_type -minutes -steps
                          +points() +describe() +to_dict() +intensity_level()
                 LowIntensityWorkout   points() = minutes / 5
                 HighIntensityWorkout  points() = minutes x 2 / 5
 Purpose : MovementModule is COMPOSED of Workout objects. Subclasses
           OVERRIDE points(), intensity_level() and describe().
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from abc import ABC, abstractmethod

from youthvital.utils import check_day, to_int

WORKOUT_TYPES = ["Walking", "Jogging", "Cycling", "Badminton", "Futsal", "Gym / Strength",
                 "Yoga / Stretching", "Swimming", "Dance", "HIIT"]


class Workout(ABC):
    LEVEL = "Workout"

    def __init__(self, workout_id, day, workout_type, minutes, steps=0):
        if workout_type not in WORKOUT_TYPES:
            raise ValueError("Please choose a workout type from the list.")
        self.__workout_id = int(workout_id)
        self.__day = check_day(day)
        self.__workout_type = workout_type
        self.__minutes = to_int(minutes, "Minutes", 0, 600)
        self.__steps = to_int(steps or 0, "Steps", 0, 100000)
        if self.__minutes == 0 and self.__steps == 0:
            raise ValueError("Enter some minutes or steps for the workout.")

    @property
    def workout_id(self):
        return self.__workout_id

    @property
    def day(self):
        return self.__day

    @property
    def workout_type(self):
        return self.__workout_type

    @property
    def minutes(self):
        return self.__minutes

    @property
    def steps(self):
        return self.__steps

    @abstractmethod
    def points(self):
        """Vitality Points earned (FR-3.3)."""

    @abstractmethod
    def intensity_level(self):
        """'Low' or 'High'."""

    def describe(self):
        return (f"#{self.__workout_id} {self.__day} {self.__workout_type} {self.__minutes} min, "
                f"{self.__steps} steps -> {self.points()} pts")

    def to_dict(self):
        return {"workout_id": self.__workout_id, "day": self.__day, "workout_type": self.__workout_type,
                "minutes": self.__minutes, "steps": self.__steps, "level": self.intensity_level()}

    @staticmethod
    def create(level, workout_id, day, workout_type, minutes, steps=0):
        classes = {"Low": LowIntensityWorkout, "High": HighIntensityWorkout}
        if level not in classes:
            raise ValueError("Please choose Low or High intensity.")
        return classes[level](workout_id, day, workout_type, minutes, steps)

    @staticmethod
    def from_dict(raw):
        return Workout.create(raw["level"], raw["workout_id"], raw["day"], raw["workout_type"],
                              raw["minutes"], raw.get("steps", 0))


class LowIntensityWorkout(Workout):
    def points(self):
        return round(self.minutes / 5, 1)

    def intensity_level(self):
        return "Low"

    def describe(self):
        return "Low intensity: " + super().describe()


class HighIntensityWorkout(Workout):
    def points(self):
        return round(self.minutes * 2 / 5, 1)

    def intensity_level(self):
        return "High"

    def describe(self):
        return "High intensity: " + super().describe()
