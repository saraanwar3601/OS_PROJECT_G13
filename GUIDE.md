# How YouthVital works - step by step (to explain to your group)

## Step 1 - Map our class diagram to files
| Class diagram | File |
|---|---|
| JSONDatabase | `youthvital/models/json_database.py` |
| HealthModule (abstract) | `models/health_module.py` |
| Dashboard | `models/dashboard.py` |
| FoodModule + Meal, WholeFoodMeal, UltraProcessedMeal, SugarDrinkMeal | `food_module.py`, `meal.py` |
| SleepModule + SleepLog, NightSleepLog, NapLog | `sleep_module.py`, `sleep_log.py` |
| MovementModule + Workout, LowIntensityWorkout, HighIntensityWorkout | `movement_module.py`, `workout.py` |
| SocialModule + Friend + SocialActivity, Low/Medium/HighEnergyActivity | `social_module.py`, `friend.py`, `social_activity.py` |
| (added) UserAccount - login & sign up | `user_account.py` |
| GUI pages | `youthvital/gui/*.py` |

Every attribute and method name in the diagram exists in the code with the same name.

## Step 2 - What happens when you press Run
1. `main.py` → `YouthVitalApp` (the window).
2. First run only: `seed_if_empty()` creates **saby** and **demo** and a week of demo data.
3. The **LoginPage** appears.

## Step 3 - Login (UserAccount)
`UserAccount.login(db, username, password)` checks, in order:
1. Empty field → **"Wrong user input: please fill in both…"**
2. Username doesn't start with a letter (wrong initial) → **"…must start with a letter"**
3. Password hash doesn't match → **"…incorrect username or password"**

`UserAccount.register()` adds a new account to `data/accounts.json` - no limit, so unlimited users.
Passwords are stored as `sha256(salt + password)`, never as plain text.

## Step 4 - After login: one JSON file + 4 modules + Dashboard
`open_dashboard()` in `session.py` does:
```python
db = JSONDatabase("data/users/saby.json")
modules = [FoodModule(db, name, matric), SleepModule(...), MovementModule(...), SocialModule(...)]
dashboard = Dashboard(modules, db)        # aggregation: Dashboard has 4 HealthModules
```
Each module **loads its own objects** from `db.read("food", "meals")` etc.

## Step 5 - HealthModule and polymorphism (your best Q&A example)
`HealthModule` is abstract: it has `#key, #name, #score, #developer, #matric` and forces every module to write
`calculate_score()`, `show_menu()` and `save_to_json()` (and they also override `describe()`).

The Dashboard just loops:
```python
sum(m.calculate_score() * 0.25 for m in self.modules)
```
Same call, four different formulas:
| Module | calculate_score() |
|---|---|
| Food | 80% Nourishment Score (average `nourishment_value()` × 100) + 20% water (8 glasses) |
| Sleep | 50% counted hours vs target + 30% quality + 20% screen-free buffer kept |
| Movement | average of minutes/30, steps/8000, breaks/4 (each max 100%) |
| Social | 60% mood + 40% friends kept in touch (energy × 20 if no friends yet) |

## Step 6 - The second level of polymorphism (subclasses of the "record" classes)
- `Meal.nourishment_value()` → WholeFood 1.0, UltraProcessed 0.0, SugarDrink 0.0; `sugar_load()` → 0, 1, 3
- `SleepLog.counted_hours()` → Night = hours, Nap = hours × 0.5
- `Workout.points()` → Low = minutes / 5, High = minutes × 2 / 5
- `SocialActivity.suitable_for(energy)` → Low ≤ 2, Medium == 3, High ≥ 4

So `predict_crash()` just adds up `sugar_load()` and doesn't care which kind of meal it is.

## Step 7 - Overloading (the `int | str` in our diagram)
Python has no Java-style overloading, so we use `@singledispatchmethod` - the version is chosen by the argument type:
```python
food.find_meal(5)        # int  -> the meal with ID 5
food.find_meal("rice")   # str  -> list of meals containing "rice"
```
Each module has 3: Food `add_meal / find_meal / recommend`, Sleep `add_log / find_log / wind_down`,
Movement `add_workout / find_workout / suggest_break`, Social `add_friend / find_friend / check_in`.
In the GUI, the **Find** box calls the int version if you type a number and the str version if you type text.

## Step 8 - Composition vs aggregation
- **Composition (◆)**: FoodModule creates and deletes its Meals - a Meal can't exist without it. Same for SleepLog, Workout, Friend, SocialActivity.
- **Aggregation (◇)**: Dashboard receives modules that were created outside it.
- **Dependency (- - >)**: every module uses JSONDatabase `read()` / `write()`.

## Step 9 - How modules share data (low coupling)
In `save_to_json()`, Food writes `shared.food_score` and Sleep writes `shared.sleep_quality`.
`MovementModule.suggest_workout()` **reads** those two values - it never touches the Food or Sleep objects:
- sleep quality ≤ 2 → Low energy workout
- sleep ≥ 4 and food ≥ 60 → High energy workout
- otherwise → Medium

## Step 10 - The GUI
- `BasePage` (abstract) → `LoginPage`, `SignUpPage`, `DashboardPage`, `ModulePage`
- `ModulePage` (abstract) → `FoodPage`, `SleepPage`, `MovementPage`, `SocialPage`
- Every module page has the same buttons, named after the diagram methods:
  **Add Meal → add_meal()**, **Update Meal → modify_meal()**, **Delete Meal → delete_meal()**, **Find Meal → find_meal()**.
  (Log / Workout / Friend on the other pages.)
- Update flow: click a row → it loads into the form → change it → **Update** → the module's `modify_…()` → `save_to_json()` → page refreshes.

## Step 11 - Tests
`tests/test_youthvital.py` has 24 tests with the same IDs as the report (TC-F, TC-S, TC-M, TC-W, TC-A). Run:
```bash
python -m unittest discover tests -v
```

## Quick Q&A answers
- **Encapsulation?** Private `__attributes` + `@property`; constructors validate input; `JSONDatabase.read()` returns a copy.
- **Abstraction?** HealthModule, Meal, SleepLog, Workout, SocialActivity use `ABC` + `@abstractmethod`.
- **Inheritance?** 5 hierarchies (see Step 5/6) + the UI pages.
- **Why JSON?** The SRS asks for a shared JSON database, and it needs no installation.
- **What did we change from our diagram?** Added UserAccount (login), fixed the Dashboard arrow to aggregation,
  SugarDrinkMeal nourishment 0.0, spelling of UltraProcessedMeal, attributes for SocialActivity, a few GUI helpers (green in the diagram).
