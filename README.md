# YouthVital 💜
**The Holistic Youth Health & Balanced Lifestyle Optimizer**
TMN2223 Object-Oriented Software Development - Group Project (UNIMAS FCSIT)

A Python + Tkinter desktop app, built exactly from our group's class diagram:
`Dashboard`, `JSONDatabase`, abstract `HealthModule` → `FoodModule`, `SleepModule`, `MovementModule`, `SocialModule`,
and their parts `Meal`, `SleepLog`, `Workout`, `Friend`, `SocialActivity` (each with subclasses).

```
Vitality Score = Food×0.25 + Sleep×0.25 + Movement×0.25 + Connection×0.25
```

## Run (VS Code)
1. Install **Python 3.10+** from python.org (Tkinter included). Linux: `sudo apt install python3-tk`.
2. VS Code → File → Open Folder → `YouthVital`.
3. Open `main.py` and press ▶ Run, or:
```bash
python main.py              # GUI
python main.py --console    # console driver - calls every class/method and prints a trace
python main.py --reset      # delete saved data and start fresh
python -m unittest discover tests -v   # 24 test cases
```
No pip packages, no database server.

## Login accounts (created on first run)
| Username | Password | |
|---|---|---|
| saby | Saby1234 | 7 days of demo data |
| demo | Demo1234 | empty account |

Anyone can create more accounts with **Create an account** (unlimited).

## Before you submit
Put your names and matric numbers in **`youthvital/config.py`** - they appear on every module page
(`HealthModule.developer` / `matric`). Also replace `<Member X Name>` in the file headers and the report.

## Structure
```
main.py                     driver
youthvital/config.py        member names
youthvital/models/          JSONDatabase, UserAccount, HealthModule, Dashboard,
                            FoodModule+Meal, SleepModule+SleepLog, MovementModule+Workout,
                            SocialModule+Friend+SocialActivity, session.py
youthvital/gui/             YouthVitalApp, BasePage, ModulePage, Login/SignUp/Dashboard pages, 4 module pages
tests/                      test cases
docs/                       class diagrams + report
data/                       accounts.json + users/<username>.json (created on first run)
```

## GitHub
```bash
git init
git add .
git commit -m "YouthVital OOSD group project"
git branch -M main
git remote add origin https://github.com/<your-username>/YouthVital.git
git push -u origin main
```

AI usage: generated with Claude (Anthropic) from our prompt and class diagram; reviewed and tested by the group.
