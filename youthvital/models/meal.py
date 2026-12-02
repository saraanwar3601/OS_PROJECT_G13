"""
/****************************************************************
 Classes Meal (abstract), WholeFoodMeal, UltraProcessedMeal, SugarDrinkMeal
 Implemented by: <Member 1 Name> (<Matric 1>)  -- Food module
 Class diagram : Meal: -meal_id -food_name -time -day
                       +nourishment_value() +sugar_load() +describe() +to_dict()
                 WholeFoodMeal      nourishment_value() = 1.0, sugar_load = 0
                 UltraProcessedMeal nourishment_value() = 0.0, sugar_load = 1
                 SugarDrinkMeal     nourishment_value() = 0.0, sugar_load = 3
                 (the diagram shows 1.0 for SugarDrinkMeal - we used 0.0 so a
                  sugary drink does not score like whole food; see report)
 Purpose : FoodModule is COMPOSED of Meal objects. Each subclass
           OVERRIDES nourishment_value(), sugar_load() and describe().
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from abc import ABC, abstractmethod

from youthvital.utils import check_day, parse_time


class Meal(ABC):
    TYPE = "Meal"

    def __init__(self, meal_id, food_name, time, day):
        if not str(food_name).strip():
            raise ValueError("Please enter the food name.")
        parse_time(time)
        day = check_day(day)
        self.__meal_id = int(meal_id)
        self.__food_name = str(food_name).strip()
        self.__time = str(time).strip()
        self.__day = str(day).strip()

    @property
    def meal_id(self):
        return self.__meal_id

    @property
    def food_name(self):
        return self.__food_name

    @property
    def time(self):
        return self.__time

    @property
    def day(self):
        return self.__day

    @abstractmethod
    def nourishment_value(self):
        """0.0 - 1.0"""

    @abstractmethod
    def sugar_load(self):
        """0 - 3"""

    def describe(self):
        return f"#{self.__meal_id} {self.__day} {self.__time} {self.__food_name} ({self.TYPE})"

    def to_dict(self):
        return {"meal_id": self.__meal_id, "food_name": self.__food_name, "time": self.__time,
                "day": self.__day, "type": self.TYPE}

    # ------------------------------------------------------------ factory
    @staticmethod
    def create(meal_type, meal_id, food_name, time, day):
        classes = {cls.TYPE: cls for cls in (WholeFoodMeal, UltraProcessedMeal, SugarDrinkMeal)}
        if meal_type not in classes:
            raise ValueError("Please choose a meal type: Whole Food, Ultra-Processed or Sugar Drink.")
        return classes[meal_type](meal_id, food_name, time, day)

    @staticmethod
    def from_dict(raw):
        return Meal.create(raw["type"], raw["meal_id"], raw["food_name"], raw["time"], raw["day"])


class WholeFoodMeal(Meal):
    TYPE = "Whole Food"

    def nourishment_value(self):
        return 1.0

    def sugar_load(self):
        return 0

    def describe(self):
        return super().describe() + " - great fuel"


class UltraProcessedMeal(Meal):
    TYPE = "Ultra-Processed"

    def nourishment_value(self):
        return 0.0

    def sugar_load(self):
        return 1

    def describe(self):
        return super().describe() + " - try a whole-food swap"


class SugarDrinkMeal(Meal):
    TYPE = "Sugar Drink"

    def nourishment_value(self):
        return 0.0

    def sugar_load(self):
        return 3

    def describe(self):
        return super().describe() + " - energy crash risk"


MEAL_TYPES = [WholeFoodMeal.TYPE, UltraProcessedMeal.TYPE, SugarDrinkMeal.TYPE]
