#OOS PROJECT 
"""
=====================================================================
 YouthVital - The Holistic Youth Health & Balanced Lifestyle Optimizer
 TMN2223 Object-Oriented Software Development - Group Project 

 DRIVER PROGRAM - combines every class from the class diagram:
   JSONDatabase, Dashboard, HealthModule,
   FoodModule  + Meal (WholeFoodMeal, UltraProcessedMeal, SugarDrinkMeal)
   SleepModule + SleepLog (NightSleepLog, NapLog)
   MovementModule + Workout (LowIntensityWorkout, HighIntensityWorkout)
   SocialModule + Friend + SocialActivity (Low/Medium/HighEnergyActivity)
   UserAccount (login / sign up)

 Group members: edit youthvital/config.py

 HOW TO RUN (Python 3.10+, no pip packages, no database server):
   python main.py              -> GUI
   python main.py --console    -> console demo that calls every class
   python main.py --reset      -> delete all data and start fresh
   python -m unittest discover tests -v   -> run the test cases


=====================================================================
"""
import argparse
import os
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
sys.path.insert(0, BASE_DIR)


def run_gui():
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter is missing. Reinstall Python from python.org (tick 'tcl/tk'), "
              "or on Ubuntu run: sudo apt install python3-tk")
        sys.exit(1)
    from youthvital.gui.app import YouthVitalApp
    YouthVitalApp(DATA_DIR).mainloop()


def run_console():
    from youthvital.models import Friend, WholeFoodMeal, NapLog, HighIntensityWorkout, UserAccount
    from youthvital.models.session import open_accounts, open_dashboard, seed_if_empty
    from youthvital.utils import today_str

    seed_if_empty(DATA_DIR)
    accounts = open_accounts(DATA_DIR)
    print("\n--- UserAccount.login ---")
    print(UserAccount.login(accounts, "saby", "wrongpass1")[1])
    print(UserAccount.login(accounts, "9saby", "Saby1234")[1])
    account, _ = UserAccount.login(accounts, "saby", "Saby1234")
    dash = open_dashboard(DATA_DIR, account.username)
    food, sleep = dash.get_module("food"), dash.get_module("sleep")
    move, social = dash.get_module("movement"), dash.get_module("social")
    today = today_str()

    print("\n--- show_menu() and describe() on every module (polymorphism) ---")
    for m in dash.modules:
        m.show_menu()
        print("  ", m.describe())

    print("\n--- FoodModule ---")
    meal = food.add_meal(WholeFoodMeal(9000, "Console fruit bowl", "10:00", today))      # add_meal(Meal)
    food.modify_meal(meal.meal_id, {"type": "Sugar Drink", "food_name": "Console bubble tea"})
    print("find_meal(int):", food.find_meal(9000).describe())
    print("find_meal(str):", [m.food_name for m in food.find_meal("console")])
    print("recommend(5):", food.recommend(5)[:2], "| recommend('20 mins'):", food.recommend("20 mins")[:1])
    print("predict_crash():", food.predict_crash(today) or "none")
    food.delete_meal(9000)

    print("\n--- SleepModule ---")
    nap = sleep.add_log(NapLog(9200), today, "14.00", "14.40", 4, 0)) # add_log(SleepLog)
    night = sleep.add_log({"type": "Night sleep", "day": today, "bed_time": "23,00",
                           "wake_time": "06.30", "quality": 4, "screen_free_min": 45}) # add_log(dict)
    sleep.modify_log(night.log_id, {"quality" : 5})
    print ("find_log(int):", sleep.find_log(9200). describe())
    print ("find_log(str):", [l.log_id for l in sleep.find_log(today)])
    print ("calc_sleep_debt(7):", sleep.calc_sleep_debt(7), "| (3):", sleep.calc_sleep_debt(3))
    print ("wind_down(2):", sleep.wind_down(2))
    print ("wind_down('Breathing'):", sleep.wind_down("Breathing"))
    print ("screen_free_compliance():", sleep.screen_free_compliance(today))
    print ("calculate_score():", sleep.calculate_score())
    sleep.delete_log(9200)
    sleep.delete_log(night.log_id)
           
   
    print("\n--- MovementModule ---")
    w = move.add_workout(HighIntensityWorkout(9100, today, "Console HIIT", 20, 2500))   # add_workout(Workout)
    move.add_workout({"workout_id": 9101, "workout_type": "Console yoga", "minutes": 15})  # add_workout(dict)
    move.modify_workout(w.workout_id, {"intensity": "Low", "workout_type": "Console stretch"})
    print("find_workout(int):", move.find_workout(9100).describe())
    print("find_workout(str):", [x.workout_type for x in move.find_workout("console")])
    print("suggest_workout():", move.suggest_workout()[:2])
    print("suggest_break(75):", move.suggest_break(75))
    print("suggest_break('Cardio'):", move.suggest_break("Cardio"))
    print("total_points():", move.total_points(), "| calculate_score():", move.calculate_score())
    move.delete_workout(9100)
    move.delete_workout(9101)
    
    print("\n--- SocialModule ---")
   
    print("\n--- Dashboard.show_dashboard() ---")
    dash.show_dashboard()


def main():
    parser = argparse.ArgumentParser(description="YouthVital driver program")
    parser.add_argument("--console", action="store_true", help="console demo instead of GUI")
    parser.add_argument("--reset", action="store_true", help="delete all saved data first")
    args = parser.parse_args()
    if args.reset and os.path.isdir(DATA_DIR):
        shutil.rmtree(DATA_DIR)
        print("All data deleted - demo accounts will be recreated.")
    run_console() if args.console else run_gui()


if __name__ == "__main__":
    main()

