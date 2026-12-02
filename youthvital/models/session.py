"""
session.py - builds the objects for one logged-in user and creates the
demo accounts on the first run.

    data/accounts.json          -> all UserAccount records
    data/users/<username>.json  -> that user's JSONDatabase (all 4 modules + shared)

Default accounts (created automatically the first time):
    saby / Saby1234   youth user with 7 days of demo data
    demo / Demo1234   empty youth user

AI Usage: Generated with Claude (Anthropic); reviewed by the group.
"""
import os
import random

from youthvital import utils
from youthvital.config import MEMBERS
from youthvital.models.dashboard import Dashboard
from youthvital.models.food_module import FoodModule
from youthvital.models.friend import Friend
from youthvital.models.json_database import JSONDatabase
from youthvital.models.movement_module import MovementModule
from youthvital.models.sleep_module import SleepModule
from youthvital.models.social_module import SocialModule
from youthvital.models.user_account import UserAccount
from youthvital.utils import last_n_dates

DEFAULT_ACCOUNTS = [("saby", "Saby", "Saby1234"), ("demo", "Demo Student", "Demo1234")]


def open_accounts(data_dir):
    return JSONDatabase(os.path.join(data_dir, "accounts.json"))


def open_dashboard(data_dir, username):
    """Create the user's JSONDatabase, the 4 modules and the Dashboard."""
    db = JSONDatabase(os.path.join(data_dir, "users", f"{username.lower()}.json"))
    modules = [FoodModule(db, *MEMBERS["food"]), SleepModule(db, *MEMBERS["sleep"]),
               MovementModule(db, *MEMBERS["movement"]), SocialModule(db, *MEMBERS["social"])]
    return Dashboard(modules, db)


def seed_if_empty(data_dir):
    accounts = open_accounts(data_dir)
    if accounts.keys("accounts"):
        return False
    previous, utils.TRACE_ENABLED = utils.TRACE_ENABLED, False
    for username, name, password in DEFAULT_ACCOUNTS:
        UserAccount.register(accounts, username, name, password, password)
    _demo_week(open_dashboard(data_dir, "saby"))
    utils.TRACE_ENABLED = previous
    print("[session] Default accounts created: saby/Saby1234, demo/Demo1234")
    return True


def _demo_week(dashboard):
    rng = random.Random(7)
    food, sleep = dashboard.get_module("food"), dashboard.get_module("sleep")
    move, social = dashboard.get_module("movement"), dashboard.get_module("social")
    meals = [("Overnight oats", "Whole Food", "08:00"), ("Nasi lemak", "Ultra-Processed", "08:30"),
             ("Chicken rice + veg", "Whole Food", "13:00"), ("Instant noodles", "Ultra-Processed", "20:00"),
             ("Grilled fish + rice", "Whole Food", "19:30"), ("Bubble tea", "Sugar Drink", "15:30")]
    for i, day in enumerate(last_n_dates(7)):
        for j in range(3):
            name, kind, time = meals[(i + j * 2) % len(meals)]
            food.add_meal({"type": kind, "food_name": name, "time": time, "day": day})
        food.log_water(day, rng.randint(3, 8))
        sleep.add_log({"type": "Night sleep", "day": day, "bed_time": rng.choice(["23:00", "23:30", "00:30"]),
                       "wake_time": rng.choice(["06:30", "07:00", "07:30"]), "quality": rng.randint(2, 5),
                       "screen_free_min": rng.choice([0, 15, 30, 45])})
        if i % 3 == 0:
            sleep.add_log({"type": "Nap", "day": day, "bed_time": "14:00", "wake_time": "14:40",
                           "quality": 4, "screen_free_min": 0})
        move.add_workout({"level": rng.choice(["Low", "High"]), "day": day,
                          "workout_type": rng.choice(["Walking", "Jogging", "Badminton", "Gym / Strength"]),
                          "minutes": rng.choice([15, 20, 30, 45]), "steps": rng.randint(3000, 9000)})
        for _ in range(rng.randint(1, 4)):
            move.log_break(day)
    days = last_n_dates(12)
    social.add_friend(Friend("Aina", 7, days[-3]))
    social.add_friend(Friend("Hafiz", 14, days[-2]))
    social.add_friend(Friend("Mei Ling", 3, days[0]))
    social.check_in("Normal", 3)
