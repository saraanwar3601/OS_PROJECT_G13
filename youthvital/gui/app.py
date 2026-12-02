"""
/****************************************************************
 Class YouthVitalApp  (main window / page controller)
 Implemented by: All members (integration)
 Purpose : Opens the accounts JSONDatabase, and after login builds the
           user's Dashboard (4 modules + their JSONDatabase). Pages ask
           the app to show_page(name); they never create each other,
           which keeps the pages loosely coupled.
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk

from youthvital.gui.auth_pages import LoginPage, SignUpPage
from youthvital.gui.dashboard_page import DashboardPage
from youthvital.gui.food_page import FoodPage
from youthvital.gui.movement_page import MovementPage
from youthvital.gui.sleep_page import SleepPage
from youthvital.gui.social_page import SocialPage
from youthvital.gui.theme import COLORS
from youthvital.gui.widgets import setup_ttk_styles
from youthvital.models.session import open_accounts, open_dashboard, seed_if_empty
from youthvital.utils import trace


class YouthVitalApp(tk.Tk):
    WIDTH, HEIGHT = 460, 780
    PAGES = {"login": LoginPage, "signup": SignUpPage, "dashboard": DashboardPage,
             "food": FoodPage, "sleep": SleepPage, "movement": MovementPage, "social": SocialPage}

    def __init__(self, data_dir):
        super().__init__()
        self.title("YouthVital - Holistic Youth Health")
        self.geometry(f"{self.WIDTH}x{min(self.HEIGHT, self.winfo_screenheight() - 80)}")
        self.minsize(440, 560)
        self.configure(bg=COLORS["bg"])
        setup_ttk_styles(self)
        self.__data_dir = data_dir
        seed_if_empty(data_dir)
        self.__accounts = open_accounts(data_dir)
        self.__account = None
        self.__dashboard = None
        self.__page = None
        self.prefill_username = ""
        self.__container = tk.Frame(self, bg=COLORS["bg"])
        self.__container.pack(fill="both", expand=True)
        self.show_page("login")

    @property
    def accounts(self):
        return self.__accounts

    @property
    def account(self):
        return self.__account

    @property
    def dashboard(self):
        return self.__dashboard

    @property
    def current_page(self):
        return self.__page

    def show_page(self, name):
        if name not in ("login", "signup") and self.__dashboard is None:
            name = "login"                               # pages after login need a user
        if self.__page is not None:
            self.__page.destroy()
        self.__page = self.PAGES[name](self.__container, self)
        self.__page.pack(fill="both", expand=True)
        trace(self, "show_page", name)

    def on_login(self, account):
        self.__account = account
        self.__dashboard = open_dashboard(self.__data_dir, account.username)
        self.prefill_username = ""
        self.show_page("dashboard")

    def logout(self):
        self.__account = None
        self.__dashboard = None
        self.show_page("login")
