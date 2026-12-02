"""
/****************************************************************
 Classes LoginPage, SignUpPage  (BasePage subclasses)
 Implemented by: All members (shared UI)
 Purpose : First screen. Empty fields, a username with a wrong initial
           character, or a wrong username/password all show the
           "Wrong user input" warning. SignUpPage lets an unlimited
           number of users register (UserAccount.register).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk

from youthvital.gui import widgets
from youthvital.gui.base_page import BasePage
from youthvital.gui.theme import COLORS, font
from youthvital.models.user_account import UserAccount


class LoginPage(BasePage):
    def build(self):
        self._username = tk.StringVar(value=self._app.prefill_username)
        self._password = tk.StringVar()
        self._show = tk.BooleanVar(value=False)
        self._attempts = 0

        top = tk.Frame(self, bg=COLORS["bg"])
        top.pack(fill="x", pady=(46, 18))
        logo = tk.Canvas(top, width=84, height=84, bg=COLORS["bg"], highlightthickness=0)
        widgets.draw_icon(logo, "logo", 42, 42, 76, COLORS["primary"], COLORS["bg"])
        logo.pack()
        tk.Label(top, text="YouthVital", bg=COLORS["bg"], fg=COLORS["text"], font=font(24, "bold")).pack(pady=(10, 0))
        tk.Label(top, text="Balance your food, sleep, movement & friendships", bg=COLORS["bg"],
                 fg=COLORS["muted"], font=font(10)).pack()

        card = widgets.RoundedCard(self, padding=22)
        card.pack(fill="x", padx=26)
        body = card.inner
        tk.Label(body, text="Welcome back", bg=COLORS["card"], fg=COLORS["text"], font=font(15, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(body, text="Log in to continue", bg=COLORS["card"], fg=COLORS["muted"], font=font(9),
                 anchor="w").pack(fill="x", pady=(0, 12))
        widgets.field_label(body, "USERNAME").pack(fill="x")
        self._user_entry = widgets.styled_entry(body, self._username)
        self._user_entry.pack(fill="x", ipady=7, pady=(3, 10))
        widgets.field_label(body, "PASSWORD").pack(fill="x")
        self._pass_entry = widgets.styled_entry(body, self._password, show="•")
        self._pass_entry.pack(fill="x", ipady=7, pady=(3, 4))
        tk.Checkbutton(body, text="Show password", variable=self._show, command=self._toggle,
                       bg=COLORS["card"], fg=COLORS["muted"], activebackground=COLORS["card"],
                       selectcolor=COLORS["card"], font=font(9), bd=0, highlightthickness=0).pack(anchor="w")
        widgets.RoundedButton(body, "Log In", self.on_login, height=44).pack(fill="x", pady=(14, 8))
        link = tk.Label(body, text="New here?  Create an account  →", bg=COLORS["card"], fg=COLORS["primary"],
                        font=font(10, "bold"), cursor="hand2")
        link.pack(pady=(4, 0))
        link.bind("<Button-1>", lambda e: self._app.show_page("signup"))
        tk.Label(self, text="Demo accounts:  saby / Saby1234   •   demo / Demo1234", bg=COLORS["bg"],
                 fg=COLORS["muted"], font=font(8)).pack(side="bottom", pady=14)
        self._user_entry.bind("<Return>", lambda e: self._pass_entry.focus_set())
        self._pass_entry.bind("<Return>", lambda e: self.on_login())
        (self._pass_entry if self._username.get() else self._user_entry).focus_set()

    def _toggle(self):
        self._pass_entry.configure(show="" if self._show.get() else "•")

    def fill(self, username, password):
        self._username.set(username)
        self._password.set(password)

    def on_login(self):
        account, message = UserAccount.login(self._app.accounts, self._username.get(), self._password.get())
        if account is None:
            self._attempts += 1
            self._password.set("")
            self.warn(f"{message}\n\nFailed attempts: {self._attempts}")
            return
        self._app.on_login(account)


class SignUpPage(BasePage):
    FIELDS = [("full_name", "FULL NAME", None), ("username", "USERNAME", None),
              ("password", "PASSWORD", "•"), ("confirm", "CONFIRM PASSWORD", "•")]

    def build(self):
        self.make_header("Create account", "Join YouthVital - unlimited users", back_to="login")
        card = widgets.RoundedCard(self, padding=22)
        card.pack(fill="x", padx=26, pady=(10, 0))
        body = card.inner
        self._vars = {}
        for key, label, show in self.FIELDS:
            self._vars[key] = tk.StringVar()
            widgets.field_label(body, label).pack(fill="x")
            entry = widgets.styled_entry(body, self._vars[key], show=show)
            entry.pack(fill="x", ipady=6, pady=(3, 9))
            if key == "full_name":
                entry.focus_set()
        tk.Label(body, text="Username: 3-20 characters, must start with a letter.\n"
                            "Password: at least 6 characters with letters and numbers.",
                 bg=COLORS["card"], fg=COLORS["muted"], font=font(8), justify="left", anchor="w").pack(fill="x")
        widgets.RoundedButton(body, "Create Account", self.on_sign_up, height=44, bg=COLORS["primary"],
                              hover=COLORS["dark"]).pack(fill="x", pady=(14, 4))

    def fill(self, **values):
        for key, value in values.items():
            self._vars[key].set(value)

    def on_sign_up(self):
        v = {k: var.get() for k, var in self._vars.items()}
        account, message = UserAccount.register(self._app.accounts, v["username"], v["full_name"],
                                                v["password"], v["confirm"])
        if account is None:
            self.warn(message)
            return
        self.info(message, "Account created")
        self._app.prefill_username = account.username
        self._app.show_page("login")
