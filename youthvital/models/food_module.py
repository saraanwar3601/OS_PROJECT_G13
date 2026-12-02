"""
/****************************************************************
 Class FoodModule  ("Fuel & Nourish" - SRS Module 1)
 Implemented by: <Member 1 Name> (<Matric 1>)
 Superclass    : HealthModule (INHERITANCE)
 Class diagram : -meals: Meal[]  -water: dict  -recommender  -predictor
                 +add_meal() +modify_meal() +delete_meal()
                 +find_meal(int | str) +nourishment_score() +predict_crash()
                 +recommend(int | str) +calculate_score() +show_menu()
                 +save_to_json()
 Composition   : FoodModule 1 <>-- 0..* Meal
 Overloaded    : add_meal(Meal | dict), find_meal(int | str), recommend(int | str)
 Overridden    : calculate_score, show_menu, save_to_json, describe
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from functools import singledispatchmethod

from youthvital.models.health_module import HealthModule
from youthvital.models.meal import Meal
from youthvital.utils import check_day, parse_time, today_str, trace, to_int


class FoodModule(HealthModule):
    WATER_TARGET = 8

    def __init__(self, database, developer, matric):
        super().__init__("food", "Fuel & Nourish", database, developer, matric)
        self.__meals = []                       # composition: list[Meal]
        self.__water = {}                       # day -> glasses of water
        self.__recommender = {                  # Easy-Healthy recommender (FR-1.2): prep minutes -> ideas
            5: ["Overnight oats with banana", "Wholemeal bread + peanut butter + apple",
                "Greek yoghurt with nuts", "Boiled eggs + cucumber"],
            10: ["Egg-and-veg instant noodles (half seasoning)", "Tuna sandwich with lettuce",
                 "Fried rice with egg and frozen mixed veg", "Banana-oat smoothie"],
            20: ["Chicken & vegetable stir-fry with rice", "Tomato egg soup with tofu",
                 "Wholemeal pasta with sardines", "Mee hoon soup with greens and egg"],
        }
        self.__predictor = {"sugar_threshold": 3, "crash_after_hours": 2}   # energy crash predictor (FR-1.3)
        self.__load()

    # ------------------------------------------------------------ JSON
    def __load(self):
        self.__meals = [Meal.from_dict(m) for m in self._database.read("food", "meals", [])]
        self.__water = self._database.read("food", "water", {})

    def save_to_json(self):
        self._database.write("food", "meals", [m.to_dict() for m in self.__meals])
        self._database.write("food", "water", self.__water)
        self._database.write("shared", "food_score", self.calculate_score())     # read by MovementModule
        trace(self, "save_to_json", f"{len(self.__meals)} meals")

    # ------------------------------------------------------------ queries
    @property
    def meals(self):
        return sorted(self.__meals, key=lambda m: (m.day, m.time, m.meal_id), reverse=True)

    def meals_on(self, day):
        return [m for m in self.__meals if m.day == day]

    def get_water(self, day):
        return int(self.__water.get(day, 0))

    def score_day(self):
        return self._pick_day([m.day for m in self.__meals] + list(self.__water))

    # ------------------------------------------------------------ ADD (overloaded)
    @singledispatchmethod
    def add_meal(self, meal):
        raise TypeError("add_meal() accepts a Meal object or a dict.")

    @add_meal.register(Meal)
    def _(self, meal):
        if self.find_meal(meal.meal_id) is not None:
            raise ValueError(f"Meal ID {meal.meal_id} already exists.")
        self.__meals.append(meal)
        self.save_to_json()
        trace(self, "add_meal", f"(Meal) {meal.describe()}")
        return meal

    @add_meal.register(dict)
    def _(self, data):
        meal = Meal.create(data.get("type"), self._next_id(self.__meals, "meal_id"), data.get("food_name", ""),
                           data.get("time") or "12:00", data.get("day") or today_str())
        trace(self, "add_meal", "(dict)")
        return self.add_meal(meal)

    # ------------------------------------------------------------ MODIFY / DELETE
    def modify_meal(self, meal_id, data):
        old = self.find_meal(int(meal_id))
        if old is None:
            raise KeyError(f"Meal #{meal_id} was not found.")
        new = Meal.create(data.get("type", old.TYPE), old.meal_id, data.get("food_name", old.food_name),
                          data.get("time", old.time), data.get("day", old.day))   # type may change -> new subclass
        self.__meals[self.__meals.index(old)] = new
        self.save_to_json()
        trace(self, "modify_meal", f"#{meal_id}")
        return new

    def delete_meal(self, meal_id):
        meal = self.find_meal(int(meal_id))
        if meal is None:
            raise KeyError(f"Meal #{meal_id} was not found.")
        self.__meals.remove(meal)
        self.save_to_json()
        trace(self, "delete_meal", f"#{meal_id}")
        return True

    # ------------------------------------------------------------ FIND (overloaded)
    @singledispatchmethod
    def find_meal(self, query):
        raise TypeError("find_meal() accepts an int ID or a str food name.")

    @find_meal.register(int)
    def _(self, query):
        return next((m for m in self.__meals if m.meal_id == query), None)

    @find_meal.register(str)
    def _(self, query):
        trace(self, "find_meal", f"(str) '{query}'")
        return [m for m in self.meals if query.lower().strip() in m.food_name.lower()]

    # ------------------------------------------------------------ water (water: dict)
    def log_water(self, day, change=1):
        day = check_day(day)
        self.__water[day] = max(0, min(20, self.get_water(day) + to_int(change, "Water change", -20, 20)))
        self.save_to_json()
        trace(self, "log_water", f"{day}: {self.__water[day]} glasses")
        return self.__water[day]

    # ------------------------------------------------------------ scores
    def nourishment_score(self, day=None):
        """Average nourishment_value() of the day's meals x 100 (polymorphic call on each Meal)."""
        meals = self.meals_on(day or self.score_day())
        if not meals:
            return 0.0
        return round(100 * sum(m.nourishment_value() for m in meals) / len(meals), 1)

    def calculate_score(self, day=None):
        """80% Nourishment Score + 20% water target."""
        day = day or self.score_day()
        if not self.meals_on(day) and not self.get_water(day):
            return self._set_score(0)
        water_ratio = min(self.get_water(day) / self.WATER_TARGET, 1.0)
        return self._set_score(0.8 * self.nourishment_score(day) + 20 * water_ratio)

    # ------------------------------------------------------------ FR-1.3 energy crash predictor (predictor)
    def predict_crash(self, day=None):
        day = day or self.score_day()
        meals = self.meals_on(day)
        total_sugar = sum(m.sugar_load() for m in meals)          # polymorphic sugar_load()
        if total_sugar < self.__predictor["sugar_threshold"]:
            return ""
        sugary = max((m for m in meals if m.sugar_load() > 0), key=lambda m: m.time)
        hour, minute = parse_time(sugary.time)
        crash = (hour + self.__predictor["crash_after_hours"]) % 24
        label = f"{crash % 12 or 12}:{minute:02d} {'AM' if crash < 12 else 'PM'}"
        trace(self, "predict_crash", label)
        return f"High sugar load ({total_sugar}). Anticipating an energy crash around {label}."

    # ------------------------------------------------------------ FR-1.2 recommender (overloaded)
    @singledispatchmethod
    def recommend(self, prep):
        raise TypeError("recommend() accepts int minutes or a str like '10 mins'.")

    @recommend.register(int)
    def _(self, prep):
        bucket = 5 if prep <= 5 else 10 if prep <= 10 else 20
        trace(self, "recommend", f"(int) {prep} min")
        return list(self.__recommender[bucket])

    @recommend.register(str)
    def _(self, prep):
        digits = "".join(c for c in prep if c.isdigit())
        trace(self, "recommend", f"(str) '{prep}'")
        return self.recommend(int(digits) if digits else 10)

    # ------------------------------------------------------------ overridden
    def show_menu(self):
        return self._print_menu(["Add Meal", "Modify Meal", "Delete Meal", "Find Meal", "Log Water",
                                 "Predict Crash", "Recommend Meal"])

    def describe(self):
        day = self.score_day()
        return (f"{super().describe()} | {len(self.meals_on(day))} meals, "
                f"{self.get_water(day)}/{self.WATER_TARGET} glasses")

    def summary(self):
        day = self.score_day()
        return f"{len(self.meals_on(day))} meals  |  {self.get_water(day)}/{self.WATER_TARGET} glasses"

    def advice(self):
        crash = self.predict_crash()
        if crash:
            return crash
        day = self.score_day()
        if not self.meals_on(day):
            return "Log your first meal today to see your Nourishment Score."
        left = self.WATER_TARGET - self.get_water(day)
        if left > 0:
            return f"Drink {left} more glass(es) of water today."
        return "Great fuel today - keep choosing whole foods."
